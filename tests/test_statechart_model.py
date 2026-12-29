"""One test per scenario of the `statechart-model` spec (define-core-system change)."""

from pathlib import Path

import pytest

from kbeffort import CONTEXT_SWITCH, TRAVERSAL, Edge, ModelError, Statechart

IIITB = Path(__file__).resolve().parent.parent / "examples" / "iiitb" / "model.json"


@pytest.fixture(scope="module")
def iiitb() -> Statechart:
    return Statechart.load(IIITB)


def dst(chart: Statechart, src: str, key: str) -> str | None:
    for e in chart.out(src):
        if e.key == key:
            return e.dst
    return None


def edge(chart: Statechart, src: str, key: str) -> Edge:
    for e in chart.out(src):
        if e.key == key:
            return e
    raise AssertionError(f"no {key} transition from {src}")


# A page with Header, Main and Footer regions, as in the shop example.
def page_model(skip: bool = False) -> dict:
    return {
        "name": "page",
        "contexts": {
            "P": {
                "interaction": True, "ring": True, "wrap": False,
                "order": ["P.H", "P.M", "P.F"], "initial": "P.H",
            },
            "P.H": {"parent": "P", "interaction": False, "states": ["p.skip", "p.logo"]},
            "P.M": {"parent": "P", "interaction": False, "states": ["p.a", "p.b"]},
            "P.F": {"parent": "P", "interaction": False, "states": ["p.help"]},
            "Q": {"states": ["q.link"], "ring": True},
        },
        "edges": [
            {"from": "p.skip", "key": "Enter", "to": "p.a"},
            {"from": "q.link", "key": "Enter", "to": "P"},
        ],
    }


# --------------------------------------------------------------- Hierarchical structure


def test_nested_context_states_belong_to_the_parent(iiitb):
    assert iiitb.in_context("5", "S2")
    assert iiitb.in_context("5", "S1")
    assert not iiitb.in_context("5", "S3")
    assert set(iiitb.members("S1")) == {"1", "2", "3", "4", "5", "6"}


def test_every_state_has_exactly_one_innermost_context(iiitb):
    assert iiitb.context_of("5") == "S2"
    assert iiitb.context_of("2") == "S1"


def test_a_state_in_two_contexts_is_rejected():
    bad = {"contexts": {"A": {"states": ["x"]}, "B": {"states": ["x"]}}}
    with pytest.raises(ModelError, match="more than one context"):
        Statechart.from_dict(bad)


# ----------------------------------------------------------------------- Identifiers


def test_same_identifier_for_a_state_and_a_context_is_rejected():
    bad = {"contexts": {"A": {"states": ["B"]}, "B": {"states": ["y"]}}}
    with pytest.raises(ModelError, match="identifier B .*both a state and a context"):
        Statechart.from_dict(bad)


# ------------------------------------------------------------ Nested contexts and pages


def test_dropdown_opens_as_a_nested_context(iiitb):
    assert iiitb.contexts["S2"].parent == "S1"
    e = edge(iiitb, "2", "Enter")
    assert e.dst == "4"
    assert iiitb.classify(e) == CONTEXT_SWITCH


def test_link_navigates_to_a_new_top_level_page(iiitb):
    assert iiitb.contexts["S3"].parent is None
    e = edge(iiitb, "5", "Enter")
    assert e.dst == "7"
    assert iiitb.classify(e) == CONTEXT_SWITCH


def test_dismissing_a_nested_context_returns_to_the_opener(iiitb):
    for s in ("4", "5", "6"):
        assert dst(iiitb, s, "Esc") == "2"


# ----------------------------------------------------------------- Keyboard transitions


def test_destination_context_means_its_initial_state(iiitb):
    assert dst(iiitb, "4", "Enter") == "11"  # (4, Enter, S5): initial state of S5


def test_destination_may_be_a_state():
    model = {
        "contexts": {
            "Prod": {"states": ["prod.add"], "ring": True},
            "Mini": {"parent": "Prod", "states": ["m.view", "m.close"], "ring": True},
        },
        "edges": [
            {"from": "prod.add", "key": "Enter", "to": "Mini"},
            {"from": "m.close", "key": "Enter", "to": "prod.add"},
        ],
    }
    chart = Statechart.from_dict(model)
    assert dst(chart, "m.close", "Enter") == "prod.add"
    assert dst(chart, "prod.add", "Enter") == "m.view"


def test_key_without_a_transition_is_not_an_edge(iiitb):
    assert dst(iiitb, "1", "Esc") is None
    assert dst(iiitb, "1", "Enter") is None


def test_nondeterministic_model_is_rejected():
    bad = {
        "contexts": {"A": {"states": ["a", "b", "c"]}},
        "edges": [
            {"from": "a", "key": "Enter", "to": "b"},
            {"from": "a", "key": "Enter", "to": "c"},
        ],
    }
    with pytest.raises(ModelError, match="nondeterministic"):
        Statechart.from_dict(bad)


# ------------------------------------------------------------------------ Initial state


def test_page_opens_at_the_first_element_of_its_header():
    chart = Statechart.from_dict(page_model())
    assert chart.initial_state("P") == "p.skip"
    assert dst(chart, "q.link", "Enter") == "p.skip"


def test_plain_context_opens_at_its_initial_state(iiitb):
    assert iiitb.initial_state("S3") == "7"


# ------------------------------------------------------------------------- Focus order


def test_shift_tab_goes_backwards(iiitb):
    assert dst(iiitb, "7", "Shift+Tab") == "10"


def test_order_spans_regions():
    chart = Statechart.from_dict(page_model())
    assert dst(chart, "p.logo", "Tab") == "p.a"  # last Header element to first Main element
    assert dst(chart, "p.b", "Tab") == "p.help"
    assert dst(chart, "p.a", "Shift+Tab") == "p.logo"


def test_nested_context_not_listed_by_its_parent_keeps_its_own_order(iiitb):
    assert dst(iiitb, "4", "Tab") == "5"
    assert dst(iiitb, "6", "Tab") == "4"
    for s in iiitb.members("S1"):
        for e in iiitb.out(s):
            if e.key in ("Tab", "Shift+Tab") and iiitb.context_of(s) == "S1":
                assert iiitb.context_of(e.dst) == "S1"


# ----------------------------------------------------------------------------- Wrapping


def test_wrapping_order_wraps(iiitb):
    assert dst(iiitb, "10", "Tab") == "7"


def test_non_wrapping_end_does_nothing():
    chart = Statechart.from_dict(page_model())
    assert dst(chart, "p.help", "Tab") is None
    assert dst(chart, "p.skip", "Shift+Tab") is None


# -------------------------------------------------------- Interaction contexts and regions


def test_region_change_is_not_a_context_switch():
    chart = Statechart.from_dict(page_model())
    assert chart.interaction_context("p.logo") == chart.interaction_context("p.a") == "P"
    assert chart.classify(edge(chart, "p.logo", "Tab")) == TRAVERSAL


def test_interaction_is_the_default(iiitb):
    assert iiitb.contexts["S3"].interaction is True


def test_nested_interaction_context_is_the_dropdown(iiitb):
    assert iiitb.interaction_context("5") == "S2"
    assert iiitb.interaction_context("2") == "S1"


# ------------------------------------------------------------------------- Context exit


def test_exit_applies_to_every_state_of_the_context(iiitb):
    for s in ("7", "8", "9", "10"):
        assert dst(iiitb, s, "Esc") == "1"  # initial state of S1


def test_innermost_exit_wins():
    model = {
        "contexts": {
            "A": {"states": ["a1"], "ring": True},
            "B": {"parent": "A", "states": ["b1"], "ring": True},
            "Z": {"states": ["z1"], "ring": True},
        },
        "edges": [{"from": "a1", "key": "Enter", "to": "B"}],
        "exits": [
            {"context": "A", "key": "Esc", "to": "Z"},
            {"context": "B", "key": "Esc", "to": "a1"},
        ],
    }
    chart = Statechart.from_dict(model)
    assert dst(chart, "b1", "Esc") == "a1"
    assert dst(chart, "a1", "Esc") == "z1"


def test_exit_of_a_parent_reaches_nested_states():
    model = {
        "contexts": {
            "A": {"states": ["a1"], "ring": True},
            "B": {"parent": "A", "states": ["b1"], "ring": True},
            "Z": {"states": ["z1"], "ring": True},
        },
        "exits": [{"context": "A", "key": "Esc", "to": "Z"}],
    }
    chart = Statechart.from_dict(model)
    assert dst(chart, "b1", "Esc") == "z1"


# ------------------------------------------------------------------ Edge classification


def test_tab_within_a_page_is_traversal(iiitb):
    assert iiitb.classify(edge(iiitb, "1", "Tab")) == TRAVERSAL


def test_skip_link_is_traversal():
    chart = Statechart.from_dict(page_model())
    e = edge(chart, "p.skip", "Enter")
    assert e.key == "Enter"
    assert chart.classify(e) == TRAVERSAL


def test_enter_that_changes_the_interaction_context_is_a_context_switch(iiitb):
    assert iiitb.classify(edge(iiitb, "9", "Enter")) == CONTEXT_SWITCH


def test_leaving_a_page_is_a_context_switch(iiitb):
    e = edge(iiitb, "8", "Esc")
    assert e.dst == "1"
    assert iiitb.classify(e) == CONTEXT_SWITCH


def test_closing_a_dialog_is_a_context_switch():
    model = {
        "contexts": {
            "Prod": {"states": ["prod.add"], "ring": True},
            "Mini": {"parent": "Prod", "states": ["m.view", "m.close"], "ring": True},
        },
        "edges": [{"from": "m.close", "key": "Enter", "to": "prod.add"}],
    }
    chart = Statechart.from_dict(model)
    assert chart.classify(edge(chart, "m.close", "Enter")) == CONTEXT_SWITCH


def test_leaving_a_nested_context_is_a_context_switch(iiitb):
    e = edge(iiitb, "5", "Esc")
    assert e.dst == "2"
    assert iiitb.classify(e) == CONTEXT_SWITCH


def test_every_edge_has_exactly_one_class(iiitb):
    assert {iiitb.classify(e) for e in iiitb.edges} <= {TRAVERSAL, CONTEXT_SWITCH}


# --------------------------------------------------------------------------- Model file


def test_loading_a_valid_model_file(iiitb):
    assert len(iiitb.contexts) == 6
    assert len(iiitb.states) == 18
    assert iiitb.edges


def test_unknown_reference_in_a_transition_is_rejected():
    bad = {
        "contexts": {"A": {"states": ["a"]}},
        "edges": [{"from": "a", "key": "Enter", "to": "nowhere"}],
    }
    with pytest.raises(ModelError, match="nowhere"):
        Statechart.from_dict(bad)


def test_unknown_state_in_a_transition_source_is_rejected():
    bad = {
        "contexts": {"A": {"states": ["a"]}},
        "edges": [{"from": "ghost", "key": "Enter", "to": "a"}],
    }
    with pytest.raises(ModelError, match="ghost"):
        Statechart.from_dict(bad)


def test_unknown_context_in_an_exit_is_rejected():
    bad = {"contexts": {"A": {"states": ["a"]}}, "exits": [{"context": "Nope", "key": "Esc", "to": "a"}]}
    with pytest.raises(ModelError, match="Nope"):
        Statechart.from_dict(bad)


# ------------------------------------------- Checks the loader makes beyond the scenarios


@pytest.mark.parametrize(
    "bad, message",
    [
        ({"contexts": {"A": {"states": ["a"], "colour": "red"}}}, "unknown field"),
        ({"contexts": {"A": {"states": ["a"], "parent": "Z"}}}, "unknown parent Z"),
        (
            {"contexts": {"A": {"states": ["a"], "parent": "B"}, "B": {"states": ["b"], "parent": "A"}}},
            "loops",
        ),
        ({"contexts": {"A": {"states": ["a"], "initial": "nope"}}}, "nope"),
        ({"contexts": {"A": {"states": ["a"]}, "B": {"states": ["b"]}}, "edges": [], "exits": [{"context": "A", "key": "Esc", "to": "zz"}]}, "zz"),
        ({"contexts": {"A": {"states": ["a"], "ring": True, "order": ["a", "stranger"]}}}, "stranger"),
        ({"contexts": {}}, "contexts"),
    ],
)
def test_malformed_models_are_rejected_with_a_clear_error(bad, message):
    with pytest.raises(ModelError, match=message):
        Statechart.from_dict(bad)


def test_a_declared_edge_back_to_the_same_state_is_kept():
    model = {
        "contexts": {"A": {"states": ["a"], "ring": True}},
        "edges": [{"from": "a", "key": "Enter", "to": "a"}],
    }
    chart = Statechart.from_dict(model)
    assert dst(chart, "a", "Enter") == "a"  # a reload costs a keystroke
    assert chart.classify(edge(chart, "a", "Enter")) == TRAVERSAL


def test_numbers_in_the_file_are_read_as_text():
    chart = Statechart.from_dict({"contexts": {"A": {"states": [1, 2], "ring": True}}})
    assert chart.states == ["1", "2"] and dst(chart, "1", "Tab") == "2"


def test_explicit_focus_order_of_states_overrides_the_listing_order():
    model = {"contexts": {"A": {"states": ["x", "y", "z"], "ring": True, "order": ["z", "x", "y"]}}}
    chart = Statechart.from_dict(model)
    assert dst(chart, "z", "Tab") == "x" and dst(chart, "y", "Tab") == "z"
    assert chart.initial_state("A") == "z"  # no initial given: first state in focus order


@pytest.mark.parametrize(
    "bad, message",
    [
        ({"contexts": {"A": {"states": ["a"]}, "B": {"states": ["b"], "initial": "A"}}}, "not nested"),
        ({"contexts": {"A": {"states": ["a"]}, "B": {"states": ["b"], "initial": "a"}}}, "not inside"),
        ({"contexts": {"A": {"states": ["a"]}}, "edges": [{"from": "a", "to": "a"}]}, "missing key"),
        ({"contexts": {"A": {"states": ["a"]}}, "exits": [{"context": "A", "to": "a"}]}, "missing key"),
        (
            {
                "contexts": {"A": {"states": ["a", "b"]}},
                "exits": [{"context": "A", "key": "Esc", "to": "a"}, {"context": "A", "key": "Esc", "to": "b"}],
            },
            "two different exits",
        ),
        ({"contexts": {"A": {"states": [True]}}}, "identifiers must be"),
        ({"contexts": {"A": []}}, "expected an object"),
        ({"contexts": {"A": {"states": []}}}, "no states"),
    ],
)
def test_more_malformed_models(bad, message):
    with pytest.raises(ModelError, match=message):
        Statechart.from_dict(bad)
