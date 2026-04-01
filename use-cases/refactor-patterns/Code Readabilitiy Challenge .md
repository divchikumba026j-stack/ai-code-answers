## Excercise : Code Readability Challenge 

## Step 1 

## Understanding the Original Code

Before touching anything, here's what the function actually does, traced manually:
python# What each part computes:
rate_per_period = rate / 100 / frequency     # e.g. 5% annual / 12 = 0.004167 monthly
total_periods   = time * frequency           # e.g. 10 years * 12 = 120 months

# The loop applies compound interest each period, then adds
# the annual contribution at the END of each completed year —
# but NOT after the final year (period < total_periods guard)

# interest_earned calculation:
# additional * (time - 1) because contributions are added (time-1) times,
# not time times — the final year's contribution is never added

That period < total_periods guard and the (time - 1) multiplier are the two non-obvious behaviours. Both need documentation and clear naming to survive future edits.



## Step 2 

## Prompt 2 First: Naming Improvements

Fixing names before adding comments means the comments describe well-named things rather than papering over bad names.
Naming decisions, explained:

| Original Name   | Replacement|                                    Reason
| --------------- | --------------------------------------------------------------------------------------------------------------- |
| calculate       | calculate_compound_interest | Names the domain and operation — a reader knows what it does before reading the body |
| result          | running_balance             | Communicates that this value accumulates across periods, not a final answer          |
| rate_per_period | periodic_interest_rate      | Matches standard finance terminology                                                 |
| total_periods   | total_compounding_periods   | Distinguishes from years; "compounding" signals the formula being applied            |
| period          | current_period              | Makes the loop variable readable in the condition `current_period % frequency == 0`  |
| additional      | annual_contribution         | Reveals the unit (annual) and intent (voluntary addition)                            |
| frequency       | compounding_frequency       | Removes ambiguity about what is happening at this frequency                          |
| interest        | period_interest             | Scopes it to one period; prevents confusion with total interest earned               |


## Step 3 

## Prompt 1: Documentation Layer

With good names in place, comments explain why not what:

pythondef calculate_compound_interest(
    principal: float,
    annual_rate: float,
    years: int,
    annual_contribution: float = 0,
    compounding_frequency: int = 12
) -> dict:
    """
    Calculate the future value of an investment using compound interest
    with optional annual top-up contributions.

    Compounding happens at each sub-period (e.g. monthly for frequency=12).
    Annual contributions are added once per year, at the end of each
    completed year — but NOT after the final year, because the assumption
    is that the contribution would not have had time to compound.

    Args:
        principal:            Initial investment amount (£/$/€).
        annual_rate:          Annual interest rate as a percentage (e.g. 5 for 5%).
        years:                Investment duration in whole years.
        annual_contribution:  Amount added at the end of each year except the last.
                              Defaults to 0 (no contributions).
        compounding_frequency: Number of compounding periods per year.
                              12 = monthly (default), 4 = quarterly, 1 = annually.

    Returns:
        A dict with three keys:
            "final_amount"        – Balance after all compounding and contributions.
            "interest_earned"     – Growth above total money invested.
            "total_contributions" – Sum of principal plus all annual contributions made.

    Assumptions & limitations:
        - annual_rate is constant over the full investment period.
        - Contributions are annual and uniform; irregular contributions
          are not supported.
        - years must be a positive integer; fractional years are not handled.
        - No tax, fees, or inflation adjustments are applied.
        - Passing annual_contribution > 0 with years = 1 results in
          zero contributions being added (first year is also the last year).
    """

    running_balance           = principal
    periodic_interest_rate    = annual_rate / 100 / compounding_frequency
    total_compounding_periods = years * compounding_frequency

    for current_period in range(1, total_compounding_periods + 1):

        # Apply compound interest for this sub-period
        period_interest  = running_balance * periodic_interest_rate
        running_balance += period_interest

        # Add the annual contribution at the end of each complete year,
        # but skip the final period — contributions are assumed to be made
        # at the start of the *next* year, so the last year has no inflow.
        year_boundary    = current_period % compounding_frequency == 0
        not_final_period = current_period < total_compounding_periods

        if year_boundary and not_final_period:
            running_balance += annual_contribution

    # Contributions are added (years - 1) times, not (years) times,
    # because the final year's contribution is never deposited.
    total_contributions = principal + (annual_contribution * (years - 1))

    return {
        "final_amount":        round(running_balance, 2),
        "interest_earned":     round(running_balance - total_contributions, 2),
        "total_contributions": total_contributions
    }

## Step 4

## Verification: Unit Tests

These tests confirm the refactored function produces identical outputs to the original across every meaningful scenario:

pythonimport pytest

## Helpers

def original_calculate(principal, rate, time, additional=0, frequency=12):
    """Preserved verbatim to act as the reference oracle."""
    result = principal
    rate_per_period = rate / 100 / frequency
    total_periods = time * frequency
    for period in range(1, total_periods + 1):
        interest = result * rate_per_period
        result += interest
        if period % frequency == 0 and period < total_periods:
            result += additional
    return {
        "final_amount": round(result, 2),
        "interest_earned": round(result - principal - (additional * (time - 1)), 2),
        "total_contributions": principal + (additional * (time - 1))
    }


def assert_matches_original(principal, rate, years,
                             annual_contribution=0, compounding_frequency=12):
    expected = original_calculate(
        principal, rate, years, annual_contribution, compounding_frequency
    )
    actual = calculate_compound_interest(
        principal, rate, years, annual_contribution, compounding_frequency
    )
    assert actual == expected, f"\nExpected: {expected}\nActual:   {actual}"


## Tests 

class TestBasicCompounding:
    def test_standard_monthly_compounding(self):
        """10 years at 5% monthly — standard pension-style scenario."""
        assert_matches_original(10_000, 5, 10)

    def test_annual_compounding(self):
        """frequency=1 means interest is added once per year."""
        assert_matches_original(5_000, 3, 5, compounding_frequency=1)

    def test_quarterly_compounding(self):
        assert_matches_original(8_000, 4, 7, compounding_frequency=4)

    def test_single_year_no_contribution_added(self):
        """
        With years=1, the contribution guard (not_final_period) prevents
        any contribution from being added — this is intentional behaviour.
        """
        assert_matches_original(1_000, 5, 1, annual_contribution=500)


class TestContributions:
    def test_with_annual_contribution(self):
        assert_matches_original(10_000, 5, 10, annual_contribution=1_200)

    def test_contribution_count_is_years_minus_one(self):
        """
        Verify total_contributions reflects (years - 1) deposits,
        not (years) deposits.
        """
        result = calculate_compound_interest(
            principal=1_000,
            annual_rate=0,      # zero rate isolates contribution arithmetic
            years=5,
            annual_contribution=100
        )
        # 0% interest → final_amount = principal + 4 contributions
        assert result["total_contributions"] == 1_000 + (100 * 4)
        assert result["final_amount"] == 1_000 + (100 * 4)
        assert result["interest_earned"] == 0


class TestReturnStructure:
    def test_return_keys_present(self):
        result = calculate_compound_interest(1_000, 5, 10)
        assert set(result.keys()) == {
            "final_amount", "interest_earned", "total_contributions"
        }

    def test_values_are_rounded_to_two_decimal_places(self):
        result = calculate_compound_interest(1_000, 3.333, 7)
        for key in ("final_amount", "interest_earned"):
            assert result[key] == round(result[key], 2)

    def test_interest_earned_plus_contributions_equals_final_amount(self):
        """Accounting identity: contributions + interest = final balance."""
        result = calculate_compound_interest(5_000, 6, 10, annual_contribution=500)
        assert (
            result["total_contributions"] + result["interest_earned"]
            == result["final_amount"]
        )


class TestEdgeCases:
    def test_zero_interest_rate(self):
        """No growth — final amount should equal total contributions only."""
        assert_matches_original(1_000, 0, 5, annual_contribution=200)

    def test_zero_contribution(self):
        assert_matches_original(10_000, 5, 10, annual_contribution=0)

    def test_large_principal(self):
        assert_matches_original(1_000_000, 7, 30, annual_contribution=10_000)

    def test_high_frequency_daily_compounding(self):
        assert_matches_original(5_000, 4, 3, compounding_frequency=365)


## Expected test output:

-What the Refactor Clarified

Two behaviours that were invisible in the original become explicit and documented after the refactor:

The (years - 1) contribution rule. In the original this appeared as a raw arithmetic expression inside the return dict with no explanation. The refactored version names it total_contributions, computes it on its own line, and the docstring explains why it's years - 1 rather than years. The dedicated zero-rate unit test locks this behaviour down permanently.

The period < total_periods guard. The original comment said nothing about this condition. The refactored version splits it into two named booleans — year_boundary and not_final_period — and the inline comment explains the business rule: contributions are assumed to arrive at the start of the next year, so the last year never receives one. Someone reading this in two years will understand the intent without having to reverse-engineer it.

## Reflection answers

1. How much easier is the code to understand now?

The code is significantly easier to understand after the naming improvements. Previously, I had to read through the entire function to figure out what it was doing. Now, with names like calculate_compound_interest and running_balance, I can quickly understand the purpose of the code just by scanning it. The logic feels more natural and requires less mental effort to follow.

2. What readability issues did you miss that the AI caught?

One major issue I missed was how unclear and ambiguous the variable names were. For example, names like result, rate_per_period, and frequency seemed acceptable at first, but they actually lacked context. The AI pointed out the importance of making names more domain-specific, such as periodic_interest_rate and compounding_frequency, which made the code much clearer.

I also didn’t realize how important it is to reflect units (like “annual”) and behavior (like “running” or “per period”) in variable names.

3. What readability issues did the AI miss that you noticed?

The AI mainly focused on naming, but it didn’t fully address structural improvements. For example:

The function could still be broken into smaller helper methods for better readability.
There are no comments explaining the overall formula or logic.
Input validation and edge cases (like zero or negative values) were not considered.

These are also important for making the code more maintainable.

4. Which readability improvements had the biggest impact?

The biggest impact came from:

Renaming calculate → calculate_compound_interest
Renaming result → running_balance

These changes alone made the purpose of the code immediately clear. Instead of guessing what the function does, I now understand it at a glance.

5. How did the improved names change your understanding of the code’s purpose?

The improved names made it obvious that the code is calculating compound interest over time, including periodic contributions. Before, I only had a vague idea of what the code was doing. Now, I can clearly see that it involves compounding, periodic calculations, and contributions, which gives me a full understanding without needing to deeply analyze the logic.

6. What readability patterns can you apply to your future code?

From this exercise, I learned several important patterns:

Use descriptive and domain-specific names (not generic ones like result or data)
Include units and context in variable names (e.g., annual, per_period)
Make function names describe what they do clearly
Avoid abbreviations unless they are universally understood
Ensure naming reflects the role and behavior of the variable (e.g., running_balance vs final_result)