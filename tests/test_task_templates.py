import pytest
from app.task_templates import generate_task_template, get_available_templates


def test_get_available_templates():
    """Test getting available templates"""
    templates = get_available_templates()
    assert isinstance(templates, list)
    assert len(templates) > 0
    assert "sum-of-sales" in templates
    assert "markdown-to-html" in templates
    assert "github-user-created" in templates


def test_generate_task_template_round1():
    """Test generating round 1 task template"""
    template = generate_task_template("sum-of-sales", "test-seed", 1)
    
    assert "brief" in template
    assert "checks" in template
    assert isinstance(template["brief"], str)
    assert isinstance(template["checks"], list)
    assert len(template["checks"]) > 0


def test_generate_task_template_round2():
    """Test generating round 2 task template"""
    template = generate_task_template("sum-of-sales", "test-seed", 2)
    
    assert "brief" in template
    assert "checks" in template
    assert isinstance(template["brief"], str)
    assert isinstance(template["checks"], list)
    assert len(template["checks"]) > 0


def test_generate_task_template_invalid():
    """Test generating template with invalid template ID"""
    with pytest.raises(ValueError):
        generate_task_template("invalid-template", "test-seed", 1)


def test_generate_task_template_invalid_round():
    """Test generating template with invalid round number"""
    with pytest.raises(ValueError):
        generate_task_template("sum-of-sales", "test-seed", 3)
