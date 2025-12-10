#!/usr/bin/env python3
"""
Detection Rule Validation Framework

This script provides a modular framework for validating detection rules.
Validators are implemented as classes inheriting from BaseValidator.
To add a new check, create a new class and register it in the main execution block.
"""

import yaml
import os
import sys
import uuid
import argparse
from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional
from dataclasses import dataclass

# --- Core Framework ---

@dataclass
class ValidationResult:
    """Represents the result of a single validation check."""
    passed: bool
    message: str
    validator_name: str
    rule_file: str

class BaseValidator(ABC):
    """Abstract base class for all validators."""
    
    @property
    def name(self) -> str:
        return self.__class__.__name__

    @abstractmethod
    def validate(self, rule: Dict[str, Any], filename: str) -> List[ValidationResult]:
        """
        Validate the rule content.
        
        Args:
            rule: The parsed YAML content of the rule.
            filename: The name of the file being validated.
            
        Returns:
            A list of ValidationResult objects.
        """
        pass

    def _success(self, filename: str, msg: str = "OK") -> ValidationResult:
        return ValidationResult(True, msg, self.name, filename)

    def _fail(self, filename: str, msg: str) -> ValidationResult:
        return ValidationResult(False, msg, self.name, filename)


class ValidationEngine:
    """Orchestrates the validation process."""
    
    def __init__(self):
        self.validators: List[BaseValidator] = []

    def register(self, validator: BaseValidator):
        self.validators.append(validator)

    def validate_file(self, file_path: str) -> List[ValidationResult]:
        filename = os.path.basename(file_path)
        results = []
        
        try:
            with open(file_path, 'r') as f:
                content = yaml.safe_load(f)
                
            if not content:
                return [ValidationResult(False, "File is empty or invalid YAML", "Loader", filename)]
                
            for validator in self.validators:
                results.extend(validator.validate(content, filename))
                
        except Exception as e:
            return [ValidationResult(False, f"Exception during loading: {str(e)}", "Loader", filename)]
            
        return results

# --- Concrete Validators ---

class SchemaValidator(BaseValidator):
    """Ensures all required top-level fields are present."""
    
    REQUIRED_FIELDS = [
        'unique_id', 'name', 'description', 
        'severity', 'status', 'tactic', 'technique', 'search'
    ]

    def validate(self, rule: Dict[str, Any], filename: str) -> List[ValidationResult]:
        results = []
        for field in self.REQUIRED_FIELDS:
            if field not in rule:
                results.append(self._fail(filename, f"Missing required field: '{field}'"))
        
        if not results:
            return [self._success(filename, "Schema definitions present")]
        return results


class ContentValidator(BaseValidator):
    """Validates the format and values of specific fields."""
    
    VALID_SEVERITIES = [1, 2, 3, 4, 5]
    VALID_STATUSES = ['enabled', 'disabled']

    def validate(self, rule: Dict[str, Any], filename: str) -> List[ValidationResult]:
        results = []
        
        # Unique ID Check
        uid = rule.get('unique_id')
        if uid:
            try:
                uuid.UUID(str(uid))
            except ValueError:
                results.append(self._fail(filename, f"Invalid UUID format: {uid}"))

        # Severity Check
        severity = rule.get('severity')
        if severity and severity not in self.VALID_SEVERITIES:
            results.append(self._fail(filename, f"Invalid severity: {severity}. Must be 1-5."))

        # Status Check
        status = rule.get('status')
        if status and status not in self.VALID_STATUSES:
            results.append(self._fail(filename, f"Invalid status: {status}. Must be one of {self.VALID_STATUSES}"))

        return results if results else [self._success(filename, "Content checks passed")]


class BestPracticeValidator(BaseValidator):
    """Enforces team best practices (e.g. naming conventions)."""

    def validate(self, rule: Dict[str, Any], filename: str) -> List[ValidationResult]:
        results = []
        
        # Example: Description length
        desc = rule.get('description', '')
        if len(desc) < 10:
            results.append(self._fail(filename, "Description is too short (< 10 chars). Please be more descriptive."))
            
        return results if results else [self._success(filename, "Best practices passed")]

# --- Main Execution ---

def main():
    parser = argparse.ArgumentParser(description="Validate Detection Rules")
    parser.add_argument("--rules-dir", default="../rules", help="Path to rules directory")
    args = parser.parse_args()

    # Setup
    base_dir = os.path.dirname(os.path.abspath(__file__))
    rules_dir = os.path.normpath(os.path.join(base_dir, args.rules_dir))
    
    if not os.path.isdir(rules_dir):
        print(f"Error: Rules directory not found at {rules_dir}")
        sys.exit(1)

    engine = ValidationEngine()
    
    # Register Validators
    engine.register(SchemaValidator())
    engine.register(ContentValidator())
    engine.register(BestPracticeValidator())

    # Run
    files = [f for f in os.listdir(rules_dir) if f.endswith(('.yaml', '.yml'))]
    print(f"Scanned {len(files)} rule files in {rules_dir}\n")
    
    failure_count = 0
    
    for f in files:
        full_path = os.path.join(rules_dir, f)
        results = engine.validate_file(full_path)
        
        # Check for failures
        failures = [r for r in results if not r.passed]
        
        if failures:
            failure_count += 1
            print(f"FAIL: {f}")
            for fail in failures:
                print(f"  - [{fail.validator_name}] {fail.message}")
        else:
             # Basic verbosity
             print(f"PASS: {f}")

    print("\nSummary:")
    if failure_count > 0:
        print(f"FAILED. {failure_count} files contain errors.")
        sys.exit(1)
    else:
        print("SUCCESS. All rules passed validation.")
        sys.exit(0)

if __name__ == "__main__":
    main()
