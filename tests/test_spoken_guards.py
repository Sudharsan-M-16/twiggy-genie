"""Metamorphic pricing and authority checks independent of the held-out questions."""

import asyncio
from copy import deepcopy
from unittest.mock import AsyncMock

from hypothesis import given, settings
from hypothesis import strategies as st
from twiggy.agent import Agent
from twiggy.planner import Plan, amount, extract, grounded_query, read_scope

from evals.frame_audit import FRAMES

SUBJECTS = ("mint lemon rice", "ginger tofu", "copper kettle", "jasmine broth")
LIMITS = ("peanut", "gluten", "sesame")


@given(
    st.sampled_from(tuple(FRAMES.values())),
    st.sampled_from(SUBJECTS),
    st.integers(2, 99999),
    st.sampled_from(LIMITS),
    st.integers(8, 90),
)
@settings(max_examples=180, derandomize=True)
def test_postposed_spending_time_and_allergy_limits(
    frame, name, cap, exclusion, minutes
):
    raw = (
        frame.format(name=name)
        + f" under ₹{cap} without {exclusion} within {minutes} minutes"
    )
    limits = extract(raw)
    assert limits["allergens_to_exclude"] == [exclusion]
    assert limits["max_price"] == (cap * 100 - 1) / 100
    assert limits["max_eta_minutes"] == minutes
    assert amount(raw) is None
    assert read_scope(raw) == "search"
    assert grounded_query(raw, name.split()[-1], limits) == name


def test_untrusted_model_cannot_turn_an_explicit_lookup_into_a_cart_or_history_action():
    async def exercise():
        item = dict(name="Ginger tofu", dish_id="old", spice_level=1, quantity=1)
        cart = dict(items=[item], total_paise=9900, budget_paise=60000)
        for action in ("usual", "track", "preview", "add", "swap", "remove", "change"):
            for template in FRAMES.values():
                msg = template.format(name="rose lassi") + " under ₹399 without peanut"
                state = dict(
                    cart=deepcopy(cart), candidates=[item.copy()], limits=extract(msg)
                )
                agent = Agent(None, AsyncMock(), state, AsyncMock())
                agent.planner.propose.return_value = Plan(
                    action=action, query="tofu", index=1, quantity=10
                )
                agent.search = AsyncMock(return_value=[dict(name="rose lassi")])
                agent.call = AsyncMock(side_effect=AssertionError("Unrequested tool"))
                await agent.reason(msg)
                agent.search.assert_awaited_once()
                assert agent.search.await_args.args[0]["query"] == "rose lassi"
                assert state["cart"] == cart and "pending" not in state
                assert state["limits"] == extract(msg)

    asyncio.run(exercise())
