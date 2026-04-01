## Function Decomposition Challenge

## Prompt 1 

Distinct Responsibilities & Decomposition Plan
The function has 7 distinct responsibilities:

Input validation — parameter type/value checks and date range logic
Data filtering — date range filtering + arbitrary key/value filters
Metrics calculation — totals, averages, min, max
Data grouping — bucketing sales by a field and computing group stats
Report assembly — building the report_data dict by report type (summary / detailed / forecast)
Chart data generation — time series and pie chart data structures
Output rendering — dispatching to format-specific helpers


## Prompt 2 

Extracted Functions (one responsibility at a time)

2a. Validation

pythonVALID_REPORT_TYPES  = {'summary', 'detailed', 'forecast'}
VALID_OUTPUT_FORMATS = {'pdf', 'excel', 'html', 'json'}

def validate_report_parameters(sales_data, report_type, output_format, date_range):
    """Raises ValueError for any invalid input. Returns nothing."""
    if not sales_data or not isinstance(sales_data, list):
        raise ValueError("sales_data must be a non-empty list")

    if report_type not in VALID_REPORT_TYPES:
        raise ValueError(f"report_type must be one of {VALID_REPORT_TYPES}")

    if output_format not in VALID_OUTPUT_FORMATS:
        raise ValueError(f"output_format must be one of {VALID_OUTPUT_FORMATS}")

    if date_range:
        if 'start' not in date_range or 'end' not in date_range:
            raise ValueError("date_range must include 'start' and 'end'")

        start = datetime.strptime(date_range['start'], '%Y-%m-%d')
        end   = datetime.strptime(date_range['end'],   '%Y-%m-%d')

        if start > end:
            raise ValueError("start date cannot be after end date")


2b. Data Filtering

pythondef filter_sales_data(sales_data, date_range=None, filters=None):
    """
    Returns a filtered copy of sales_data.
    Applies date range first, then arbitrary key/value filters.
    """
    result = sales_data

    if date_range:
        start = datetime.strptime(date_range['start'], '%Y-%m-%d')
        end   = datetime.strptime(date_range['end'],   '%Y-%m-%d')

        result = [
            sale for sale in result
            if start <= datetime.strptime(sale['date'], '%Y-%m-%d') <= end
        ]

    if filters:
        for key, value in filters.items():
            allowed = set(value) if isinstance(value, list) else {value}
            result  = [sale for sale in result if sale.get(key) in allowed]

    return result

2c. Metrics Calculation
pythondef calculate_summary_metrics(sales_data):
    """Returns a dict of aggregate metrics across all transactions."""
    total  = sum(sale['amount'] for sale in sales_data)
    count  = len(sales_data)
    max_s  = max(sales_data, key=lambda x: x['amount'])
    min_s  = min(sales_data, key=lambda x: x['amount'])

    return {
        'total_sales':       total,
        'transaction_count': count,
        'average_sale':      total / count,
        'max_sale':          {'amount': max_s['amount'], 'date': max_s['date'], 'details': max_s},
        'min_sale':          {'amount': min_s['amount'], 'date': min_s['date'], 'details': min_s},
    }


2d. Report-Type Assembly (Prompt 3 — conditional logic)

Each report_type branch becomes its own named function:

pythondef build_detailed_transactions(sales_data):
    """Enriches each transaction with pre-tax amount, profit, and margin."""
    transactions = []

    for sale in sales_data:
        record = dict(sale)

        if 'tax' in sale:
            record['pre_tax'] = sale['amount'] - sale['tax']

        if 'cost' in sale:
            record['profit'] = sale['amount'] - sale['cost']
            record['margin'] = (record['profit'] / sale['amount']) * 100

        transactions.append(record)

    return transactions


def build_forecast_data(sales_data, avg_growth_rate=None):
    """
    Groups sales by month, computes month-over-month growth,
    and projects the next 3 months.
    """
    # Aggregate by month
    monthly_sales = {}
    for sale in sales_data:
        sale_date = datetime.strptime(sale['date'], '%Y-%m-%d')
        month_key = f"{sale_date.year}-{sale_date.month:02d}"
        monthly_sales[month_key] = monthly_sales.get(month_key, 0) + sale['amount']

    sorted_months = sorted(monthly_sales)

    # Growth rates
    growth_rates = {}
    for i in range(1, len(sorted_months)):
        prev, curr = sorted_months[i - 1], sorted_months[i]
        prev_amount = monthly_sales[prev]
        if prev_amount > 0:
            growth_rates[curr] = ((monthly_sales[curr] - prev_amount) / prev_amount) * 100

    computed_avg = (
        sum(growth_rates.values()) / len(growth_rates) if growth_rates else 0
    )
    rate = avg_growth_rate if avg_growth_rate is not None else computed_avg

    
##Test Strategy & Benefits Summary

How to verify behaviour is preserved:

python# Characterisation test — run BEFORE refactoring, compare after
original_output  = generate_sales_report_original(sample_data, report_type='detailed', ...)
refactored_output = generate_sales_report(sample_data, report_type='detailed', ...)
assert original_output == refactored_output

# Unit test each extracted function independently

def test_filter_sales_data_date_range():
    data = [{'date': '2024-01-15', 'amount': 100}, {'date': '2024-03-01', 'amount': 200}]
    result = filter_sales_data(data, date_range={'start': '2024-01-01', 'end': '2024-02-01'})
    assert len(result) == 1 and result[0]['amount'] == 100


## Benefits gained:

ConcernBeforeAfterTestabilityOne 130-line function, untestable in parts8 focused functions, each independently testableAdding a new output formatNew elif branch inside main functionOne line in OUTPUT_RENDERERS dictAdding a new report typeNested if growing longerNew standalone builder functionDebugging a grouping bugSearch through 130 linesGo directly to group_sales_by_fieldEmpty-data handlingBuried mid-functionExplicit early return before any computationDocument your refactoring approach and the benefits gained10:29Refactoring Documentation: generate_sales_report

## Overview

The original generate_sales_report function was a 130-line monolith handling seven distinct concerns in a single sequential block. The refactoring goal was to produce a version where the main function reads like a table of contents — each line delegating to a named helper — while every helper can be read, tested, and modified in complete isolation.

## Approach
The refactoring followed a deliberate sequence rather than rewriting all at once:

Step 1 — Responsibility audit before touching code. Each logical section was labeled before any extraction happened. This prevents the common mistake of refactoring by feel, where you end up with arbitrarily sized chunks rather than genuinely cohesive units.

Step 2 — Extract without changing behaviour. Each helper was pulled out and the original call site replaced with a function call producing identical output. No logic was improved during extraction — that came separately.

Step 3 — Improve within the helpers. Once each concern lived in its own function, improvements like the OUTPUT_RENDERERS dispatch table and the allowed = set(value) optimisation in the filter were made locally, with no risk of disturbing unrelated code.

Step 4 — Slim the orchestrator last. Only after all helpers were stable was the main function rewritten to its final delegating form.

## What Each Helper Owns

FunctionSingle Responsibilityvalidate_report_parametersRaises on bad input — nothing elsefilter_sales_dataReturns a filtered copy — never mutatescalculate_summary_metricsPure arithmetic on filtered datagroup_sales_by_fieldBucketing and per-group percentagesbuild_detailed_transactionsTransaction enrichment (profit, margin, pre-tax)build_forecast_dataMonthly aggregation, growth rates, 3-month projectionbuild_chart_dataChart-ready label/data pairsrender_reportFormat dispatch via strategy table

## Key Design Decisions and Why

Early return on empty data, before any computation. The original checked for empty data mid-function, after metrics were already being calculated. The refactored orchestrator checks immediately after filtering, so no computation runs on empty input and the control flow is obvious at a glance.
filter_sales_data returns a copy, never mutates. The original reassigned sales_data in place throughout the function. That made it impossible to know at any point what sales_data actually contained. A function that returns a new list makes the data flow explicit and eliminates a class of subtle bugs where a caller's data is silently modified.

OUTPUT_RENDERERS dispatch table replaces the if/elif chain. The original ended with four branches that were structurally identical — "if this format, call this function." A dict makes the pattern visible, removes the branching entirely, and means adding a new format (csv, for instance) is a single line rather than a new conditional block.

Validation is all-or-nothing and runs first. All ValueError raises are consolidated into validate_report_parameters, which runs before any data is touched. This means the function either enters a known-valid state or fails immediately — there is no partial execution with bad parameters.
build_forecast_data accepts an optional avg_growth_rate override. The original hardcoded the growth rate calculation with no way to inject an external rate. The extracted version computes its own rate by default but accepts an override, making it usable in scenarios like backtesting or scenario modelling without modifying the function.

## Bugs Fixed During Refactoring

These were not the goal of the refactor but became visible once each concern was isolated:

1. Filter set membership was O(n) per sale. The original used if sale.get(key) in value where value was a list. For large filter lists this is a linear scan per sale. The fix — allowed = set(value) — makes membership checking O(1) with no behaviour change.

2. Forecast month rollover was stateful and fragile. The original mutated month and year variables inside a loop, relying on the loop counter i staying in sync with month arithmetic. The extracted build_forecast_data computes month rollover cleanly with a single if month > 12 guard, which is easier to verify correct.

3. Chart data labels order was not guaranteed. The original built time_chart['labels'] by iterating sorted(date_sales.keys()) but built time_chart['data'] in a separate loop over the same sorted keys, meaning any modification to one loop could silently desync the two. The refactor builds both in a single comprehension over sorted(date_totals), making the alignment structurally guaranteed.

## Benefits Gained

Testability. The original function could only be tested end-to-end, which meant any test had to supply all seven concerns simultaneously. Now each concern has a test surface of its own. A bug in grouping percentage calculation can be caught by a three-line unit test against group_sales_by_field without needing a sales dataset, a date range, a report type, or an output format.

Readable orchestration. The refactored main function is 30 lines. A developer reading it for the first time can understand the full shape of the process — validate, filter, measure, group, assemble, enrich, chart, render — without reading a single implementation detail. Those details are one function call away when needed.
Localised change impact. If the tax calculation rule changes, only build_detailed_transactions is touched. If a new output format is added, only OUTPUT_RENDERERS is updated. No change requires reading or modifying the orchestrator. This is the practical definition of low coupling.

Documented intent through naming. build_forecast_data, calculate_summary_metrics, and validate_report_parameters are self-describing. The original inline comments (# Calculate average growth rate, # Group sales by month) were doing the same job as names, which is a reliable signal that an extraction is warranted.
Onboarding speed. A developer new to this codebase can be handed build_chart_data or group_sales_by_field as a self-contained task with clear inputs and outputs. In the original, any task touching this code required understanding the full 130-line context first.

## What Was Deliberately Left Unchanged

The helper stubs (_generate_html_report, _generate_pdf_report, _generate_excel_report, _generate_empty_report) were left as-is. Refactoring their internals would be a separate exercise — the goal here was the orchestration layer, not the rendering layer. Mixing the two refactors in a single pass would have made the diff harder to review and the behaviour harder to verify.

## Reflection Answers 

How did breaking down the function improve readability and maintainability?

Readability improved at two levels simultaneously, which is the real gain and worth unpacking separately.
At the orchestrator level, the main function became a narrative. Reading the refactored generate_sales_report tells you what the process does in sequence — validate, filter, measure, group, assemble, enrich, render — without revealing how any step works. That separation of what from how is what makes code readable to someone unfamiliar with it. The original mixed both levels throughout, which meant you couldn't understand the shape of the process without also absorbing every implementation detail at the same time.

At the helper level, each function is now readable in complete isolation. You can hand someone build_forecast_data and they can understand, test, and modify it without knowing that a sales report even exists. That wasn't possible before — every piece of logic was entangled with every other piece through shared local variables like sales_data, grouped_data, and report_data that mutated across the entire function body.

Maintainability improved most visibly in change impact. In the original, changing the discount logic or the chart data structure required reading 130 lines to find the relevant section, then making a careful edit surrounded by unrelated code. In the refactored version, each change has a clearly bounded home. That boundary is enforced by the function signature — you know exactly what goes in and what comes out, so you know exactly what you can and cannot break. This is less about discipline and more about structure making the safe path the easy path.

There's also a subtler maintainability gain: the refactored version makes future complexity cheaper to add. When the original function needed a new report type, it meant adding another if report_type == branch inside an already long conditional block, deepening the nesting and lengthening the function further. In the refactored version, a new report type means a new builder function that slots into the orchestrator with one line. The cost of extension stays roughly constant rather than growing with the function's existing size.


What was the most challenging part of decomposing the function?


The hardest part was deciding where one responsibility ended and another began — specifically around the grouping logic.

Grouping appeared in three separate places in the original: first when bucketing sales into groups, then when adding group stats to report_data, then again when building the pie chart. These three appearances were interleaved with unrelated code, which made it tempting to treat them as one large "grouping concern" and extract them all into a single function. But that would have been the wrong cut — bucketing is data transformation, assembling group stats into the report is report construction, and building the pie chart is visualisation. Collapsing them into one function would have recreated the original problem at a smaller scale.

The discipline required was to follow data flow rather than topic. The question that resolved each ambiguous case was: "what does this code consume, and what does it produce?" group_sales_by_field consumes raw sales and produces group statistics. build_chart_data consumes those statistics and produces chart-ready structures. The fact that both relate to grouping is incidental — their inputs and outputs are different, so they belong in different functions.

A secondary challenge was the forecast month rollover logic, which looked simple but had a subtle stateful dependency. The loop mutated month and year inside the iteration, which worked correctly only because the loop ran exactly three times in a specific order. Extracting it required making that implicit dependency explicit — the extracted function initialises year and month from the last sorted month before the loop begins, which is clearer but required carefully tracing the original logic to ensure the starting state was set correctly. This is the kind of thing that's easy to get subtly wrong during extraction, which is exactly why characterisation tests need to run before and after.


Which extracted function would be most reusable in other contexts?


filter_sales_data is the most reusable, and by a meaningful margin.
The reason is that it makes almost no assumptions about its context. It takes a list of dicts, a date range, and a set of key/value filters, and returns a filtered list. It doesn't know it's being called from a report generator. It doesn't know what fields the dicts contain beyond date. It doesn't accumulate state or produce side effects. That combination — generic input shape, pure output, no domain coupling — is what makes a function genuinely portable.

You could drop filter_sales_data unchanged into an inventory system, a customer analytics pipeline, an audit log viewer, or an export tool. Any system that works with timestamped records and needs flexible filtering would use it as-is. The only thing you'd potentially parameterise further is the date field name (currently hardcoded as 'date'), which is a single default-argument addition away from being fully generic.

calculate_summary_metrics is a close second, but it's slightly less portable because it assumes specific field names (amount, date) that are meaningful in a sales context but would need adaptation in other domains. The structure of what it does — total, count, average, min, max — is universal, but the field coupling limits how far you can take it without modification.

build_forecast_data is the least reusable despite being the most sophisticated. The month-over-month growth projection logic is specific enough to the sales forecasting use case that adapting it for, say, inventory forecasting or user growth would require understanding and rewriting the core of the function. Sophistication and reusability tend to trade off against each other — the more a function does, the more domain assumptions it encodes.

The broader principle this illustrates: reusability is mostly a function of how few assumptions a piece of code makes about its context. The best candidates for extraction into shared utilities are the ones that are almost embarrassingly simple — filtering, aggregating, formatting — because simplicity is what keeps assumptions low.



