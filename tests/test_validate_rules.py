import pytest
import sys
import os
import uuid
from typing import Dict, Any

# Ensure we can import from tools
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from tools.validate_rules import (
    SchemaValidator,
    ContentValidator,
    BestPracticeValidator,
    ValidationResult,
    ValidationEngine
)

# --- Fixtures ---

@pytest.fixture
def base_rule():
    return {
        'unique_id': str(uuid.uuid4()),
        'name': 'Test Rule',
        'description': 'A valid test rule description that is long enough.',
        'severity': 3,
        'status': 'enabled',
        'tactic': 'Initial Access',
        'technique': 'T1000',
        'search': 'index=main'
    }

# --- SchemaValidator Tests ---

class TestSchemaValidator:
    def test_valid_schema(self, base_rule):
        validator = SchemaValidator()
        results = validator.validate(base_rule, 'test.yaml')
        assert len(results) == 1
        assert results[0].passed
        assert results[0].validator_name == 'SchemaValidator'

    def test_missing_field(self, base_rule):
        validator = SchemaValidator()
        del base_rule['unique_id']
        results = validator.validate(base_rule, 'test.yaml')
        
        # Should fail for missing unique_id
        assert any(not r.passed and "Missing required field: 'unique_id'" in r.message for r in results)

    def test_multiple_missing_fields(self, base_rule):
        validator = SchemaValidator()
        del base_rule['name']
        del base_rule['severity']
        results = validator.validate(base_rule, 'test.yaml')
        
        failures = [r for r in results if not r.passed]
        assert len(failures) == 2

# --- ContentValidator Tests ---

class TestContentValidator:
    def test_valid_content(self, base_rule):
        validator = ContentValidator()
        results = validator.validate(base_rule, 'test.yaml')
        assert len(results) == 1
        assert results[0].passed

    def test_invalid_uuid(self, base_rule):
        validator = ContentValidator()
        base_rule['unique_id'] = 'not-a-uuid'
        results = validator.validate(base_rule, 'test.yaml')
        
        failure = results[0]
        assert not failure.passed
        assert "Invalid UUID format" in failure.message

    def test_invalid_severity(self, base_rule):
        validator = ContentValidator()
        base_rule['severity'] = 10
        results = validator.validate(base_rule, 'test.yaml')
        
        failure = results[0]
        assert not failure.passed
        assert "Invalid severity" in failure.message

    def test_invalid_status(self, base_rule):
        validator = ContentValidator()
        base_rule['status'] = 'borked'
        results = validator.validate(base_rule, 'test.yaml')
        
        failure = results[0]
        assert not failure.passed
        assert "Invalid status" in failure.message

# --- BestPracticeValidator Tests ---

class TestBestPracticeValidator:
    def test_valid_practices(self, base_rule):
        validator = BestPracticeValidator()
        results = validator.validate(base_rule, 'test.yaml')
        assert len(results) == 1
        assert results[0].passed

    def test_short_description(self, base_rule):
        validator = BestPracticeValidator()
        base_rule['description'] = 'Short'
        results = validator.validate(base_rule, 'test.yaml')
        
        failure = results[0]
        assert not failure.passed
        assert "Description is too short" in failure.message

# --- ValidationEngine Tests ---

def test_engine_integration(tmp_path):
    # create a dummy rule file
    rule_content = """
unique_id: "550e8400-e29b-41d4-a716-446655440000"
name: "Integration Test Rule"
description: "This is a valid description for integration test."
severity: 1
status: "enabled"
tactic: "Persistence"
technique: "T1001"
search: "foo"
    """
    p = tmp_path / "valid_rule.yaml"
    p.write_text(rule_content, encoding='utf-8')

    engine = ValidationEngine()
    engine.register(SchemaValidator())
    engine.register(ContentValidator())
    engine.register(BestPracticeValidator())

    results = engine.validate_file(str(p))
    
    failures = [r for r in results if not r.passed]
    assert len(failures) == 0

def test_engine_empty_file(tmp_path):
    p = tmp_path / "empty.yaml"
    p.write_text("", encoding='utf-8')

    engine = ValidationEngine()
    results = engine.validate_file(str(p))
    
    assert not results[0].passed
    assert "File is empty or invalid YAML" in results[0].message

def test_engine_invalid_yaml(tmp_path):
    p = tmp_path / "broken.yaml"
    p.write_text("key: [unclosed list", encoding='utf-8')

    engine = ValidationEngine()
    results = engine.validate_file(str(p))
    
    assert not results[0].passed
    assert "Exception during loading" in results[0].message
