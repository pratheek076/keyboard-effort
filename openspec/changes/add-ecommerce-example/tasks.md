## 1. Shop model (spec: example-shop)

- [ ] 1.1 Write `examples/shop/build_model.py`, which generates the baseline model and the skip-link model as JSON from one compact description of pages, regions, elements and links
- [ ] 1.2 Generate the nine pages with Header, Main and Footer regions, the nested Filters, Results, Address and Payment regions, page-level focus order without wrapping, and initial state at the first Header element
- [ ] 1.3 Generate the header links, the footer elements and the page links exactly as the spec lists them
- [ ] 1.4 Generate MiniCart nested in Product, with trapped focus, its three exits to Cart, Checkout and Add to cart, and Esc returning to Add to cart
- [ ] 1.5 Generate the skip-link design: a `skip` element first in every Header, Enter moving focus to the first element of Main
- [ ] 1.6 Add the six use case files under `examples/shop/usecases/`

## 2. Tests on the shop model (needs the core system implemented)

- [ ] 2.1 Test the structure: nine top-level pages, region order, no wrapping at the page ends, focus starting at the first Header element
- [ ] 2.2 Test the contents: Header and footer, the Main content of every page, and the link destinations, including the links to the current page
- [ ] 2.3 Test MiniCart: nested in Product, focus trapped, Esc and Close returning to Add to cart, and `in Product` holding inside it
- [ ] 2.4 Test the design variants: the skip link is the first Header element, it is traversal, and the two models differ only in the skip elements
- [ ] 2.5 Test that each of the six use cases is realizable on the baseline and that BuyProduct needs its tasks in order

## 3. Suite and comparison (spec: usecase-suite)

- [ ] 3.1 Evaluate a set of use cases on one model, reporting effort, traversal, context-switch and tied walks per use case, and showing unrealizable use cases as such
- [ ] 3.2 Report the mean effort over the realizable use cases and how many there were
- [ ] 3.3 Compare two models on the same set, reporting the effort in each and the change, and giving no change for a use case unrealizable in one of them
- [ ] 3.4 Take both means over the use cases realizable in both models and say how many were excluded
- [ ] 3.5 Add the `kbeffort suite` command for these reports
- [ ] 3.6 Write a test for every scenario of the usecase-suite spec

## 4. Check by hand

- [ ] 4.1 Work out the effort of each use case by hand on the baseline and with the skip link, and compare with the tool before recording any number
- [ ] 4.2 Run all tests and `openspec validate add-ecommerce-example`
