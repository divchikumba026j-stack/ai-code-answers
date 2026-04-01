## Exercise : Applying AI to deepen programming language understanding

## The Function Used :
## use this function 

```python
 For each possible pair of products
    for i in range(len(products)):
        if i % 100 == 0:
            print(f"Processing product {i+1} of {len(products)}")
        for j in range(len(products)):
            # Skip comparing a product with itself
            if i != j:
                product1 = products[i]
                product2 = products[j]
```


## Idiomatic Version

from itertools import combinations

def find_similar(
  products: list[Product],
  threshold: float = 150,
) -> list[tuple[str, str]]:
  return [
    (p1.name, p2.name)
    for p1, p2
    in combinations(products, 2)
    if p1.score + p2.score > threshold
  ]

## 3 key learnings


1. itertools.combinations replaces the nested range loop
It yields every unique pair exactly once — no i != j guard, roughly half the iterations, and reads like plain English: "for each pair of products."

2. @dataclass replaces raw dict access
Typed attribute access (p1.score) raises AttributeError on typos immediately. dict.get("score", 0) silently returns 0 for missing keys — hiding bugs until later.

3. Named parameters replace magic numbers
threshold=150 documents the business rule, lets callers override it, and is visible in IDE autocomplete — all without editing source code.

## 

1. List comprehensions over manual loops
[transform(x) for x in items if condition] is faster (C-level bytecode), more readable, and signals "this is a filter+transform" — not an imperative procedure with side effects.
2. Never write your own sort
Python's built-in sorted() uses Timsort (O(n log n), written in C, stable). The key=lambda pattern is universally understood. A hand-rolled bubble sort is O(n²) and a red flag in any code review.
3. Table-driven logic beats long if/elif chains
Encoding grade thresholds as data (((90, "A"), (75, "B"), ...)) means adding a new grade band is a one-line data change — not a logic edit. Extracting it into a named get_grade() helper also makes it independently testable.


## Activity 2 : Code Quality Dectective 

## The Code I Used 

##import unittest
from sales_report import generate_sales_report

class TestSalesReport(unittest.TestCase):

    def setUp(self):
        self.data = [
            {'amount': 100.0},
            {'amount': 200.0},
            {'amount': 300.0}
        ]

    def test_total_sales(self):
        result = generate_sales_report(self.data)

        self.assertEqual(result['total_sales'], 600.0)
        self.assertEqual(result['transaction_count'], 3)

    def test_empty_data(self):
        result = generate_sales_report([])

        self.assertEqual(result['total_sales'], 0)
        self.assertEqual(result['transaction_count'], 0)


if __name__ == "__main__":
    unittest.main() 


## The Code rating i get 

| Aspect          | Rating (/10) | Reason                                         |
| --------------- | ------------ | ---------------------------------------------- |
| Readability     | 7/10         | Clear structure but repetitive and verbose     |
| Performance     | 8/10         | Fine for test code                             |
| Maintainability | 6/10         | Tight coupling + duplication hurts scalability |


## Checklist i Created 

Use this when reviewing your own tests:

## General Quality

 Are variable names clear and consistent?
 Are there repeated literals (magic values)?
 Is the code DRY (no duplication)?

## Test Design

 Are tests independent?
 Are helper functions used where needed?
 Are edge cases covered?

## Python Best Practices

 Using assertAlmostEqual for floats?
 Using subTest() where appropriate?
 Avoiding unnecessary complexity?

## Maintainability

 Will small changes break many tests?
 Is test data reusable?
 Is structure flexibility

## 3 LEARNINGS 
1. Writing tests is not just about correctness, but maintainability

I learned that even if tests pass, they can still be poorly structured. Repeated code, hardcoded values, and tightly coupled assertions make tests difficult to update when the system changes. Good tests should be easy to read, modify, and extend over time.

2. Avoid duplication by using helpers and constants

I realized that repeating the same function calls and string values (like 'json' or 'summary') makes the code harder to maintain. Using helper methods and constants improves readability and reduces the risk of errors when changes are needed.

3. Tests should focus on behavior, not internal structure

I learned that tests should verify what the code does rather than how it is structured internally. Relying too much on specific dictionary keys or response formats can make tests fragile. Instead, tests should be written in a way that they still pass even if the internal implementation changes, as long as the behavior remains correct.


## Activity 3 : Understanding language feature 

## The Area im unfamiliar with ,JavaScript (generators )

 ## Al Explained 

## What is a JavaScript generator?

A generator is a special type of function that can pause its execution and resume later, producing a sequence of values over time instead of computing them all at once.

-Declared with function*
-Uses the yield keyword to return values one at a time

## Simple Example 

 function* simpleGenerator() {
  yield 1;
  yield 2;
  yield 3;
}

const gen = simpleGenerator();

console.log(gen.next()); // { value: 1, done: false }
console.log(gen.next()); // { value: 2, done: false }
console.log(gen.next()); // { value: 3, done: false }
console.log(gen.next()); // { value: undefined, done: true }

-on the above code ,,each (yields) a return value  and a (gen.next) resumes excutions from the last yield.

##  Common Mistakes to Avoid

-Forgetting * in function* → normal function won’t yield.
-Calling generator function directly → must call .next() to get values.
-Expecting yield to return a value immediately → it pauses, you must resume with .next().
-Infinite loops without control → could freeze your program.

## Small Code Implemantation:

function* quoteGenerator() {
  const quotes = [
    "The best way to get started is to quit talking and begin doing.",
    "Don't let yesterday take up too much of today.",
    "It's not whether you get knocked down, it's whether you get up."
  ];
  
  let index = 0;
  while (true) {
    yield quotes[index % quotes.length];
    index++;
  }
}

const quotes = quoteGenerator();

console.log(quotes.next().value); // First quote
console.log(quotes.next().value); // Second quote
console.log(quotes.next().value); // Third quote
console.log(quotes.next().value); // Loops back to first quote


## 3 Learnings 

1. Generators are great for lazy evaluation

You don’t need to create large arrays; values are produced on-demand.

2. yield is powerful for controlling execution

You can pause and resume code at precise points, giving fine-grained control.

3. Useful for infinite or custom sequences

Generators are perfect for streams of data, UI widgets, or iterative processes without memory overhead.