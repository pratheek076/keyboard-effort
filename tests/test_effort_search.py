"""One test per scenario of the `effort-search` spec (define-core-system change)."""

import random
from pathlib import Path

import pytest

from kbeffort import Statechart
from kbeffort import usecase as U
from kbeffort.cli import main
from kbeffort.search import Product, ProgressAutomaton, shortest
from kbeffort.usecase import completed_tasks, realizes

EXAMPLES = Path(__file__).resolve().parent.parent / "examples" / "iiitb"
MODEL = EXAMPLES / "model.json"


@pytest.fixture(scope="module")
def chart() -> Statechart:
    return Statechart.load(MODEL)


def uc_file(name: str) -> U.UseCase:
    return U.load(EXAMPLES / name)


RING = {"contexts": {"R": {"states": ["a", "b", "c", "d"], "ring": True}}}


def keys(walk) -> list[str]:
    return [e.key for e in walk]


# ------------------------------------------------ Compilation to a progress automaton


def test_three_tasks_give_four_stages():
    chart = Statechart.from_dict(RING)
    uc = U.parse("usecase U\nstart a\nT1: at b\nT2: at c\nT3: at d\n")
    auto = ProgressAutomaton(uc, chart)
    assert list(auto.stages) == [0, 1, 2, 3] and auto.accepting == 3
    assert auto.step(0, "b") == 1 and auto.step(0, "c") == 0  # only the next task advances
    assert auto.step(3, "b") == 3  # accepting stage does not move


# ------------------------------------------------- Applying the constraint to the model


def test_product_walk_projects_to_a_realizing_walk(chart):
    uc = uc_file("find_supervisor.uc")
    product = Product(chart, uc)
    node, projected = product.start, []
    assert node == ("1", 0)
    for key in "Tab Enter Tab Enter Tab Tab Enter Esc Esc Tab Enter Enter Tab Enter".split():
        edge, node = next((e, n) for e, n in product.successors(node) if e.key == key)
        projected.append(edge)
    assert product.accepting(node)
    assert realizes(uc, chart, projected)


# ------------------------------------------------------------- Shortest realizing walk


def test_detour_is_part_of_the_walk(chart):
    r = shortest(chart, uc_file("find_supervisor.uc"))
    assert r.effort == 14
    states = ["1"] + [e.dst for e in r.walk]
    assert states.count("1") == 2 and "Esc" in keys(r.walk)  # leaves and re-enters the home page


def test_walk_stops_at_the_last_task(chart):
    uc = uc_file("find_supervisor.uc")
    r = shortest(chart, uc)
    assert len(r.walk) == r.effort
    assert completed_tasks(uc, chart, r.walk) == 2
    assert completed_tasks(uc, chart, r.walk[:-1]) == 1  # the last keystroke completes the last task
    assert r.walk[-1].dst == "17"


# ------------------------------------------------ Effort is per use case, not per target


def test_shortcut_skips_a_task(chart):
    goal_only = shortest(chart, uc_file("direct_to_faculty.uc"))
    with_milestone = shortest(chart, uc_file("find_supervisor.uc"))
    assert goal_only.effort == 5 and with_milestone.effort == 14
    assert not realizes(uc_file("find_supervisor.uc"), chart, goal_only.walk)


# ------------------------------------------------------------ Expert-user assumption


def test_effort_is_the_shorter_of_several_routes():
    chart = Statechart.from_dict(RING)
    uc = U.parse("usecase U\nstart a\nT1: at b\n")
    r = shortest(chart, uc)
    assert r.effort == 1
    long_way = []
    here = "a"
    for _ in range(3):  # Shift+Tab three times also reaches b, the long way round
        e = next(e for e in chart.out(here) if e.key == "Shift+Tab")
        long_way.append(e)
        here = e.dst
    assert here == "b" and realizes(uc, chart, long_way)
    assert r.effort < len(long_way)


# -------------------------------------------------------------- One stage per keystroke


def test_one_state_satisfying_two_tasks_completes_only_one():
    model = {
        "contexts": {"A": {"states": ["a1"], "ring": True}, "B": {"states": ["b1", "b2"], "ring": True}},
        "edges": [{"from": "a1", "key": "Enter", "to": "b1"}],
    }
    chart = Statechart.from_dict(model)
    # b1 satisfies all three tasks, but one keystroke completes only one: Enter -> T1, Tab -> T2, Tab -> T3
    uc = U.parse("usecase U\nstart a1\nT1: at b1\nT2: in B\nT3: in B\n")
    r = shortest(chart, uc)
    assert r.effort == 3 and all(keys(w)[0] == "Enter" for w in r.walks)  # never fewer than three keystrokes
    assert completed_tasks(uc, chart, r.walk[:1]) == 1


# ------------------------------------------------------------------ Effort breakdown


def test_breakdown_of_a_walk(chart):
    r = shortest(chart, uc_file("find_supervisor.uc"))
    assert (r.effort, r.traversal, r.context_switch) == (14, 6, 8)
    assert r.traversal + r.context_switch == r.effort
    r5 = shortest(chart, uc_file("direct_to_faculty.uc"))
    assert (r5.effort, r5.traversal, r5.context_switch) == (5, 2, 3)


def test_seven_task_version_has_the_same_effort(chart):
    r = shortest(chart, uc_file("find_supervisor_7tasks.uc"))
    assert (r.effort, r.traversal, r.context_switch, r.tied) == (14, 6, 8, 2)


# ------------------------------------------------------------- Unrealizable use cases


def test_forbidden_key_makes_the_goal_unreachable(chart):
    r = shortest(chart, uc_file("no_esc.uc"))
    assert not r.realizable and r.walk is None and r.effort is None and r.tied == 0


# ----------------------------------------------------------------------- Tied walks


def test_two_equal_routes_round_a_ring():
    chart = Statechart.from_dict(RING)
    uc = U.parse("usecase U\nstart a\nT1: at c\n")
    r = shortest(chart, uc)
    assert r.effort == 2 and r.tied == 2
    assert sorted(tuple(keys(w)) for w in r.walks) == [("Shift+Tab", "Shift+Tab"), ("Tab", "Tab")]


def test_the_two_shortest_walks_of_the_example(chart):
    r = shortest(chart, uc_file("find_supervisor.uc"))
    assert r.tied == 2 and len(r.walks) == 2
    assert {tuple(e.key for e in w[4:6]) for w in r.walks} == {("Tab", "Tab"), ("Shift+Tab", "Shift+Tab")}


def test_the_list_is_limited(chart):
    r = shortest(chart, uc_file("find_supervisor.uc"), limit=1)
    assert r.tied == 2 and len(r.walks) == 1


# ----------------------------------------------------------------- Command-line use


def test_command_on_a_realizable_use_case(capsys):
    code = main([str(MODEL), str(EXAMPLES / "find_supervisor.uc")])
    out = capsys.readouterr().out
    assert code == 0
    assert "Effort: 14 keystrokes = traversal 6 + context-switch 8" in out
    assert "Tied shortest walks: 2" in out
    assert "1 --Tab--> 2" in out and "12 --Enter--> 17" in out
    assert out.count("--Enter-->") + out.count("--Tab-->") + out.count("--Shift+Tab-->") + out.count("--Esc-->") == 14


def test_command_on_an_unrealizable_use_case(capsys):
    code = main([str(MODEL), str(EXAMPLES / "no_esc.uc")])
    out = capsys.readouterr().out
    assert code == 1
    assert "UNREALIZABLE" in out and "-->" not in out


def test_command_reports_unknown_identifiers(tmp_path, capsys):
    bad = tmp_path / "bad.uc"
    bad.write_text("usecase U\nstart S1\nT1: in S9\n")
    assert main([str(MODEL), str(bad)]) == 2
    assert "S9" in capsys.readouterr().err


# ------------------------------------------- Cross-check against brute-force enumeration


def random_case(rng: random.Random):
    names = [f"s{i}" for i in range(rng.randint(3, 6))]
    cut = rng.randint(1, len(names) - 1)
    contexts = {"A": {"states": names[:cut]}, "B": {"states": names[cut:]}}
    if rng.random() < 0.4:
        contexts["B"]["parent"] = "A"
    edges = [
        {"from": s, "key": k, "to": rng.choice(names)}
        for s in names
        for k in ("Tab", "Enter", "Esc")
        if rng.random() < 0.6
    ]
    chart = Statechart.from_dict({"contexts": contexts, "edges": edges})
    tasks = [rng.choice(["in A", "in B", f"at {rng.choice(names)}"]) for _ in range(rng.randint(1, 3))]
    lines = ["usecase R", f"start {rng.choice(names)}"]
    if rng.random() < 0.2:
        lines.append(f"never {rng.choice(['Tab', 'Enter', 'Esc'])}")
    if rng.random() < 0.2:
        lines.append(f"avoid {rng.choice(names)}")
    lines += [f"T{i}: {t}" for i, t in enumerate(tasks, start=1)]
    return chart, U.parse("\n".join(lines))


def brute_force(chart, uc, longest):
    """Shortest realizing walks by enumerating every walk, judged only by the reference checker."""
    start = U.start_state(uc, chart)
    for length in range(1, longest + 1):
        found = []

        def walk_from(here, path):
            if len(path) == length:
                if realizes(uc, chart, path):
                    found.append(list(path))
                return
            for e in chart.out(here):
                if U.key_allowed(uc, e.key) and not U.is_avoided(uc, e.dst, chart):
                    path.append(e)
                    walk_from(e.dst, path)
                    path.pop()

        walk_from(start, [])
        if found:
            return length, found
    return None, []


def test_search_agrees_with_brute_force_on_random_models():
    rng = random.Random(2026)
    realizable = 0
    for _ in range(150):
        chart, uc = random_case(rng)
        r = shortest(chart, uc, limit=1000)
        length, found = brute_force(chart, uc, longest=7)
        if length is None:
            assert not r.realizable or r.effort > 7
            continue
        realizable += 1
        assert r.realizable and r.effort == length
        assert r.tied == len(found) and len(r.walks) == len(found)
        assert all(realizes(uc, chart, w) and len(w) == length for w in r.walks)
        as_keys = lambda ws: sorted(tuple((e.src, e.key, e.dst) for e in w) for w in ws)
        assert as_keys(r.walks) == as_keys(found)
    assert realizable > 30  # the random cases are not all trivially unrealizable
