## Context

A generic shop, not a real site. The numbers it produces compare designs; they do
not describe any real shop until a statechart is extracted from one.

State identifiers are `<page>.<element>` in lower case, for example
`product.addtocart` or `orderdetails.track`. Header and footer elements use the
same pattern, for example `home.logo` or `cart.help`.

## Decisions

- Each page is an interaction context. Header, Main and Footer are regions inside it, so moving between them is traversal.
- Within a page, Tab runs Header, then Main, then Footer in document order. It does not wrap: at either end focus leaves the page, so Tab on the last footer element does nothing.
- Nested regions inside Main (Filters and Results on Listing, Address and Payment on Checkout) follow the same rule as other regions.
- Focus starts at the first header element of every newly opened page.
- MiniCart is a modal dialog opened by Add to cart on the Product page. It is a child of Product, so `in Product` also holds inside MiniCart. Its three elements form a ring that wraps, because focus is trapped.
- The skip link is the first header element in the second design variant. Enter on it moves focus to the first element of Main. It stays inside the page, so it is traversal.
- Every header link is present on every page.
- Text entry is not counted. Elements with no listed destination do nothing on Enter.
- All keystrokes weigh 1.

## Assumptions

- The user is signed in and the cart is not empty.
- The shop's navigation is the same for every product and every order.

## Open decisions

- **Links to the current page.** A header link, or the Next link on Listing, whose destination is the page it is on reloads that page and returns focus to the top. Under the edge rule this is traversal, and from a late position it could be cheaper than tabbing back. The specs model it as stated. If it should not be modelled, say so and the requirement is removed.
- **MiniCart nesting.** The earlier prototype modelled MiniCart as a separate top-level context. Here it is nested in Product, following the nested-context rule.
