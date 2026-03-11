"""
Test that app.main can be imported without errors.
This catches syntax errors, type alias issues, and import-time failures.
"""


def test_import_app_main():
    """Test that app.main imports successfully."""
    try:
        import app.main
        assert app.main.app is not None
        assert hasattr(app.main, 'app')
    except Exception as e:
        raise AssertionError(f"Failed to import app.main: {e}") from e


def test_app_has_routers():
    """Test that all routers are registered."""
    import app.main
    
    # Check that we have routes (basic smoke test)
    assert len(app.main.app.routes) > 0, "No routes registered"
    
    # Check for health endpoint
    route_paths = [route.path for route in app.main.app.routes if hasattr(route, 'path')]
    assert '/health' in route_paths, "Health endpoint not found"


def test_internal_router_exists():
    """Test that internal router is registered."""
    import app.main
    
    route_paths = [route.path for route in app.main.app.routes if hasattr(route, 'path')]
    # Internal endpoint should be available
    internal_routes = [p for p in route_paths if '/internal' in p]
    assert len(internal_routes) > 0, "Internal router not registered"
