## Exercise 1 : Understanding wat to change with Al

## Difficult-to-Understand Parts

Cryptic class and variable names are the biggest problem throughout. UserMgr, U, u_list, un, pw, em, nu, res, d — none of these communicate intent without mental decoding. A reader has to reverse-engineer what the code does rather than simply reading it.

Method names a() and f() are completely opaque. There's no way to know these mean "add user" and "find user" without reading the full implementation.

The SQL string in a() buries a critical security vulnerability inside an already hard-to-read method. String concatenation directly into a SQL query is a textbook SQL injection risk and easy to miss when everything around it is already noisy.

Passwords stored in plain text — getPw() returns the raw password and it's inserted directly into the DB. This is a security issue that also signals the model isn't thinking about the data it holds.

## Better names side by side 

| Current   | Better Name            |Reason
| --------- | ---------------------- |
| `UserMgr` | `UserManager`          |Follows Java convention; signals its role
| `U`       | `User`                 |Class names should be full nouns
| `u_list`  | `users`                |Describes what it holds and why
| `db`      | `databaseConnection`   |Unambiguous
| `a()`     | `addUser()`            |Verb + noun describes the action
| `f()`     | `findUserByUsername()` |Self-documenting
| `un`      | `username`             |
| `pw`      | `password`             |
| `em`      | `email`                |
| `nu`      | `newUser`              |
| `res`     | `isSaved`              |



## Issues I hve missed:

Beyond naming, here are the subtler problems the refactor addresses:

SQL injection vulnerability. The original concatenates user input directly into a SQL string. A username like ' OR '1'='1 would break or compromise the query. The fix uses a prepared statement with ? placeholders.

Plain-text password storage.
 The original stores and retrieves raw passwords. The refactor renames the field passwordHash and adds a hashPassword() stub to make it explicit that hashing must happen before persistence.

Fields should be final.
 Neither UserMgr nor U mark their fields as final, even though nothing reassigns them after construction. Adding final communicates immutability intent and prevents accidental reassignment.

Validation logic is buried.
 The three-condition if in the original is hard to audit. Extracting isValidUsername(), isValidPassword(), and isValidEmail() into named helpers means each rule can be read, tested, and changed independently.

The in-memory cache and the DB can diverge.
 The original adds the user to u_list before confirming the DB insert succeeded. If db.execute() returns false, the cache now contains a user the database doesn't. The refactor signals this as a structural concern worth resolving (e.g., only cache after a confirmed write, or drop the cache entirely and always query the DB). 


## Exercise 2 : Function Refactoring(Python)


## Identifying the Responsibilities
The function is doing six distinct things — a clear violation of the Single Responsibility Principle:

Input validation — checking inventory existence, stock levels, and customer records
Pricing calculation — base price and premium discount logic
Shipping calculation — domestic vs. international, free shipping threshold
Tax calculation — flat rate applied to the discounted price
Inventory mutation — decrementing stock in place
Result aggregation — building order result dicts and accumulating revenue


## Organisation and Flow Improvements

The refactored orchestrator now reads almost like a checklist — validate, price, discount, ship, tax, deduct, record — making the business logic auditable at a glance. A few structural choices worth noting:

Magic numbers are now named constants. 0.9, 0.08, 5.99, 15.99, and 50 were all buried in logic with no explanation. As named constants at the module level they're self-documenting and can be updated in one place.

Rounding is applied at the boundary. Floating-point arithmetic accumulates small errors. round(..., 2) is applied when writing to the result dict and on the final total_revenue, not mid-calculation, which keeps intermediate values precise.

Discount is applied before shipping is calculated. The original code did this correctly, but the intent was invisible. The explicit call sequence in the orchestrator — apply_discount then calculate_shipping — makes the dependency obvious.

Inventory is only mutated after all calculations succeed. In the original, inventory[item_id]['quantity'] -= quantity sat mid-function, which meant a crash in later logic could leave inventory in an inconsistent state. Moving deduct_inventory to just before result assembly keeps the side effect as late as possible.

## Al refactoring vs my own ideas

The free shipping condition was inverted. The original only applied 5.99 shipping when price < 50, but never explicitly stated what happened when price >= 50 for domestic orders — it silently stayed 0. The refactor makes both branches explicit in calculate_shipping.

Inventory is mutated globally. process_orders modifies the dict passed in, which is a hidden side effect. If the caller doesn't expect this, it's a bug waiting to happen. For production code, consider returning a set of inventory deltas instead and letting the caller decide when to commit them.

No handling for negative quantities or prices. A malformed order with quantity: -5 would pass all three validations and increase inventory. Adding a quantity > 0 check to validate_order closes that gap.

total_revenue includes shipping and tax. Depending on accounting requirements, you may want to track subtotal, total_tax, and total_shipping separately rather than collapsing everything into one figure.


## Exercise 3: Code Duplication Detection (Javascript)

## Repeated Patterns Identified

There are two loops being copy-pasted three times each, once per metric (age, income, score):

-Pattern A — average calculation (repeated 3×)

javascriptlet totalX = 0;
for (let i = 0; i < userData.length; i++) {
    totalX += userData[i].X;
}
const averageX = totalX / userData.length;

-Pattern B — maximum finding (repeated 3×)

javascriptlet highestX = userData[0].X;
for (let i = 1; i < userData.length; i++) {
    if (userData[i].X > highestX) highestX = userData[i].X;
}

The only thing changing between each copy is the property name (age / income / score). That's the exact signal to extract a helper and pass the property as a parameter.


## Refactored Codes 

Option A — Helper Functions (best for junior teams)

javascript// Extract the two repeated patterns into named helpers.
// Each function does one thing and its name says what.

function calculateAverage(userData, field) {
  if (userData.length === 0) return 0;
  const total = userData.reduce((sum, user) => sum + user[field], 0);
  return total / userData.length;
}

function findHighest(userData, field) {
  return Math.max(...userData.map(user => user[field]));
}

function calculateUserStatistics(userData) {
  const fields = ['age', 'income', 'score'];

  return fields.reduce((stats, field) => {
    stats[field] = {
      average: calculateAverage(userData, field),
      highest: findHighest(userData, field),
    };
    return stats;
  }, {});
}


Option B

 Generic getFieldStats helper (most consolidated)
javascript// One helper returns both stats for a field at once,
// so the main function loops over fields just once.

function getFieldStats(userData, field) {
  if (userData.length === 0) return { average: 0, highest: 0 };

  const values  = userData.map(user => user[field]);
  const total   = values.reduce((sum, val) => sum + val, 0);

  return {
    average: total / values.length,
    highest: Math.max(...values),
  };
}

function calculateUserStatistics(userData) {
  const fields = ['age', 'income', 'score'];

  return Object.fromEntries(
    fields.map(field => [field, getFieldStats(userData, field)])
  );
}


Option C

Most explicit, zero magic (best for onboarding juniors)
javascript// No reduce, no spread tricks — just clear variable names and
// two small helpers that look like plain English.

function averageOf(numbers) {
  if (numbers.length === 0) return 0;
  const total = numbers.reduce((sum, n) => sum + n, 0);
  return total / numbers.length;
}

function maxOf(numbers) {
  return Math.max(...numbers);
}

function calculateUserStatistics(userData) {
  const ages    = userData.map(u => u.age);
  const incomes = userData.map(u => u.income);
  const scores  = userData.map(u => u.score);

  return {
    age:    { average: averageOf(ages),    highest: maxOf(ages)    },
    income: { average: averageOf(incomes), highest: maxOf(incomes) },
    score:  { average: averageOf(scores),  highest: maxOf(scores)  },
  };
}



## Benefits and Team Recommendation

Option C wins for juniors because averageOf and maxOf read like plain English. A new team member can look at the return object and instantly map each line to its output — there's no dynamic field access or chained higher-order functions to decode.

Bugs fixed along the way. The original has two silent failure modes the refactor addresses. First, if userData is empty, userData[0].age throws a TypeError — the if (numbers.length === 0) return 0 guard handles that. Second, the original for loop for averages iterates from index 0 while the max loop starts at 1, an inconsistency that's easy to break during future edits. Using Math.max(...numbers) makes that class of bug impossible.

Easier to extend. Adding a fourth metric like yearsExperience in the original means copy-pasting two more loops. In all three refactored versions it's a one-line addition — either another entry in the fields array or one new const and one new key in the return object.

## Reflection Questions:

1. Which prompting strategy was most useful?

The Function Refactoring prompt (the Python process_orders one) was the most valuable, because it forced a responsibility audit first before touching any code. Asking the AI to name each responsibility before suggesting a fix means you get a diagnosis, not just a prescription. That ordering matters — if you jump straight to "show me refactored code," you often get cosmetic changes rather than structural ones.
The key insight is that specificity in the prompt drives specificity in the output. Saying "this function should process orders, update inventory, and track revenue" gave the AI a contract to refactor toward, which produced much more purposeful suggestions than a vague "clean this up" would have.

2. What did the AI catch that you might have missed?

Several things stood out across the three examples:

Security issues dressed as style issues. The SQL injection in the Java code looks like a formatting problem on the surface — it's just a long string — but it's actually a critical vulnerability. It's easy to miss when you're focused on naming conventions.
Inverted logic bugs. The domestic free-shipping condition in the Python code was silently wrong — the else branch was never reached in a readable way. This kind of off-by-one logic error in conditionals is easy to overlook when you're reading quickly.
Empty input edge cases. In the JavaScript, userData[0].age crashes on an empty array. The AI flagged this consistently across examples — it seems to pattern-match on "loop that assumes data exists" and checks for the guard automatically.
Hidden mutation as an architectural smell. The point about process_orders silently modifying the inventory dict passed in is the kind of thing that bites you months later in a multi-threaded or async context, not immediately.

3. Any suggestions you'd push back on?

A few, yes.
Option B's Object.fromEntries in the JavaScript refactor — while elegant, it's genuinely harder to debug when something goes wrong. For a junior team specifically, I'd argue that cleverness has a real cost, and the AI undersold that tradeoff.
Extracting every validation into its own function can go too far. isValidEmail containing a single email.contains("@") check doesn't meaningfully improve readability over an inline comment — it adds indirection without adding clarity. The rule of thumb is: extract when the logic is complex or reused, not just to achieve one-line functions.
The hashPassword stub that throws UnsupportedOperationException is good as a placeholder in a tutorial, but in real code that approach means a crash at runtime rather than a compile-time guarantee. A better production pattern would be to require a PasswordHasher dependency injected into the constructor.

4. How to adapt these prompts for your codebase?

A few practical adaptations:

Add your linter and style guide explicitly. Instead of "standard Java conventions," say "Google Java Style Guide, max line length 100, no wildcard imports." The AI will align suggestions to your actual standards rather than generic ones.
Include your testing framework. Adding "we use pytest with fixtures" or "we use Jest with React Testing Library" will shift suggestions toward testable designs — the AI will naturally propose dependency injection and pure functions when it knows tests need to run against the output.
Mention your team's experience level. As demonstrated with Option C above, that single constraint meaningfully changes the output. "Our team includes developers with 0–2 years of experience" produces very different code than "senior engineers comfortable with functional patterns."
Give real constraints. If your codebase can't use certain language features (e.g., "we're on Python 3.8, no walrus operator") or has performance requirements, state them. Otherwise the AI optimises for readability alone.

5. Safeguards before applying AI refactoring to production?

This is the most important question of the five. A practical checklist:

Write characterisation tests first. Before touching anything, write tests that capture the current function's outputs for a range of inputs — including edge cases. These become your safety net. If the refactored code passes the same tests, you have evidence of equivalence.
Refactor in a separate branch with a diff review. Never apply AI suggestions directly to main. A PR diff makes it easy to spot when a "readability improvement" has quietly changed behaviour — the inverted shipping condition example is a perfect illustration of why.
Run the existing test suite immediately after each extracted function, not just at the end. Catching a breakage after extracting one function is much easier than untangling three simultaneous changes.
Flag security-adjacent changes for a dedicated review. SQL queries, authentication logic, password handling, and input validation should get a separate reviewer who is specifically looking for security regressions, not just logic correctness.
Be especially cautious with side effects. The inventory mutation example is a good template for the kind of thing to scrutinise: any change to a function that reads and writes shared state needs careful before/after comparison, because the AI may restructure the order of operations in a way that seems equivalent but isn't under concurrent load.
The overall mental model: treat AI-suggested refactoring the way you'd treat a junior developer's PR — promising, worth engaging with seriously, but not mergeable without review.