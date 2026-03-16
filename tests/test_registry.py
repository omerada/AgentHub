"""Tests for the agent registry."""

from agenthub.registry import AGENT_MAP, get_agent_module, list_agent_keys


class TestRegistry:
    def test_all_10_agents_registered(self) -> None:
        assert len(AGENT_MAP) == 10

    def test_list_agent_keys(self) -> None:
        keys = list_agent_keys()
        assert "seo" in keys
        assert "startup" in keys
        assert "blog" in keys
        assert len(keys) == 10

    def test_get_agent_module(self) -> None:
        mod = get_agent_module("seo")
        assert hasattr(mod, "run")
        assert hasattr(mod, "SEOAgent")

    def test_get_unknown_agent(self) -> None:
        try:
            get_agent_module("nonexistent")
            assert False, "Should raise KeyError"
        except KeyError as e:
            assert "nonexistent" in str(e)

    def test_all_agents_importable(self) -> None:
        """Verify every registered agent can be imported and has a run() function."""
        for key in list_agent_keys():
            mod = get_agent_module(key)
            assert callable(getattr(mod, "run", None)), f"Agent '{key}' has no run() function"
