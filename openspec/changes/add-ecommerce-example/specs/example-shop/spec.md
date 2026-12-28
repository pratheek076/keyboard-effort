## ADDED Requirements

### Requirement: Shop pages
The shop model SHALL contain nine pages, each a top-level interaction context: Home, Listing, Product, Cart, Checkout, Confirmation, Account, Orders and OrderDetails.

#### Scenario: Pages are top-level
- **WHEN** the shop model is loaded
- **THEN** each of the nine pages SHALL be a top-level context and none SHALL be a child of another page

### Requirement: Page layout and focus order
Each page SHALL contain three regions in this order: Header, Main and Footer. Tab SHALL move focus through the page in that order and SHALL NOT wrap, so Tab on the last element of the page and Shift+Tab on the first element of the page SHALL do nothing. Focus SHALL start at the first element of the Header whenever a page is opened.

#### Scenario: Tab from header into main
- **WHEN** focus is on the last Header element of a page and Tab is pressed
- **THEN** focus SHALL move to the first element of Main and the transition SHALL be traversal

#### Scenario: No wrap at the end of the page
- **WHEN** focus is on the last Footer element and Tab is pressed
- **THEN** focus SHALL stay where it is

#### Scenario: Newly opened page
- **WHEN** a link opens the Cart page
- **THEN** focus SHALL be on the first Header element of Cart

### Requirement: Header and footer content
Without the skip link, the Header of every page SHALL hold four links in this order: logo, search, account and cart. The Footer of every page SHALL hold two elements in this order: help and returns, and these SHALL have no destination.

#### Scenario: Header on any page
- **WHEN** the Header of the Orders page is read in focus order
- **THEN** its elements SHALL be orders.logo, orders.search, orders.account and orders.cart

### Requirement: Header link destinations
On every page, Enter on logo SHALL open Home, on search SHALL open Listing, on account SHALL open Account and on cart SHALL open Cart.

#### Scenario: Cart link from the product page
- **WHEN** Enter is pressed on product.cart
- **THEN** the Cart page SHALL open and the transition SHALL be a context-switch

#### Scenario: Link to the current page
- **WHEN** Enter is pressed on home.logo
- **THEN** Home SHALL reload with focus on its first Header element, and the transition SHALL be classified by the edge rule

### Requirement: Main content
The Main region of each page SHALL hold the elements given in the scenarios below, in focus order.

#### Scenario: Home
- **WHEN** the Main region of Home is read in focus order
- **THEN** its elements SHALL be home.electronics, home.fashion, home.deals and home.featured

#### Scenario: Listing
- **WHEN** the Main region of Listing is read in focus order
- **THEN** it SHALL hold a Filters region (listing.price, listing.brand, listing.rating), then a Results region (listing.card1 to listing.card4), then listing.next
- **AND** Filters and Results SHALL be regions, not interaction contexts

#### Scenario: Product
- **WHEN** the Main region of Product is read in focus order
- **THEN** its elements SHALL be product.thumb1, product.thumb2, product.size, product.qty, product.addtocart and product.wishlist

#### Scenario: Cart
- **WHEN** the Main region of Cart is read in focus order
- **THEN** its elements SHALL be cart.qty, cart.remove, cart.promo, cart.applypromo, cart.checkout and cart.continue

#### Scenario: Checkout
- **WHEN** the Main region of Checkout is read in focus order
- **THEN** it SHALL hold an Address region (checkout.name, checkout.street, checkout.city, checkout.zip), then a Payment region (checkout.card, checkout.expiry, checkout.cvv), then checkout.placeorder

#### Scenario: Confirmation
- **WHEN** the Main region of Confirmation is read in focus order
- **THEN** its elements SHALL be confirmation.vieworder and confirmation.continue

#### Scenario: Account
- **WHEN** the Main region of Account is read in focus order
- **THEN** its elements SHALL be account.myorders, account.profile and account.signout

#### Scenario: Orders
- **WHEN** the Main region of Orders is read in focus order
- **THEN** its elements SHALL be orders.order1, orders.order2 and orders.order3

#### Scenario: OrderDetails
- **WHEN** the Main region of OrderDetails is read in focus order
- **THEN** its elements SHALL be orderdetails.track, orderdetails.returnitem and orderdetails.invoice

#### Scenario: Region membership
- **WHEN** focus is on listing.brand
- **THEN** `in Listing` SHALL hold

### Requirement: Page link destinations
Enter on a Main element SHALL open the page given in the scenarios below, and every Main element not named there SHALL have no destination.

#### Scenario: Home links
- **WHEN** Enter is pressed on home.electronics, home.fashion or home.deals
- **THEN** Listing SHALL open
- **AND** Enter on home.featured SHALL open Product

#### Scenario: Listing links
- **WHEN** Enter is pressed on any of listing.card1 to listing.card4
- **THEN** Product SHALL open
- **AND** Enter on listing.next SHALL open Listing, standing for the next page of results

#### Scenario: Cart links
- **WHEN** Enter is pressed on cart.checkout
- **THEN** Checkout SHALL open
- **AND** Enter on cart.continue SHALL open Home

#### Scenario: Checkout link
- **WHEN** Enter is pressed on checkout.placeorder
- **THEN** Confirmation SHALL open

#### Scenario: Confirmation links
- **WHEN** Enter is pressed on confirmation.vieworder
- **THEN** OrderDetails SHALL open
- **AND** Enter on confirmation.continue SHALL open Home

#### Scenario: Account and Orders links
- **WHEN** Enter is pressed on account.myorders
- **THEN** Orders SHALL open
- **AND** Enter on orders.order1, orders.order2 or orders.order3 SHALL open OrderDetails

#### Scenario: Add to cart is not a page link
- **WHEN** Enter is pressed on product.addtocart
- **THEN** no page SHALL open, and the MiniCart dialog SHALL open instead

#### Scenario: Element without destination
- **WHEN** Enter is pressed on orderdetails.invoice
- **THEN** focus SHALL stay where it is

### Requirement: MiniCart dialog
MiniCart SHALL be a modal interaction context nested in Product and opened by Enter on product.addtocart, with three elements in this order: minicart.viewcart, minicart.checkout and minicart.close. Focus SHALL be trapped, so Tab and Shift+Tab SHALL wrap within the three elements. Enter on viewcart SHALL open Cart, on checkout SHALL open Checkout, and on close SHALL return focus to product.addtocart. Esc SHALL also return focus to product.addtocart.

#### Scenario: Dialog opens nested
- **WHEN** Enter is pressed on product.addtocart
- **THEN** focus SHALL move to minicart.viewcart, MiniCart SHALL be a child of Product, and the transition SHALL be a context-switch

#### Scenario: Focus is trapped
- **WHEN** focus is on minicart.close and Tab is pressed
- **THEN** focus SHALL move to minicart.viewcart

#### Scenario: Dismiss with Esc
- **WHEN** Esc is pressed inside MiniCart
- **THEN** focus SHALL return to product.addtocart

#### Scenario: Membership inside the dialog
- **WHEN** focus is on minicart.close
- **THEN** both `in MiniCart` and `in Product` SHALL hold

### Requirement: Modelling assumptions
The shop model SHALL assume a signed-in user and a non-empty cart. Text entry SHALL NOT be counted as keystrokes, and a text field SHALL be treated as a focusable element only.

#### Scenario: Form fields
- **WHEN** focus is on checkout.street
- **THEN** it SHALL be reachable by Tab like any other element and no keystroke SHALL be counted for typing in it

### Requirement: Design variants
The example SHALL define two designs of the same shop that differ only in the skip link. The baseline SHALL have no skip link. The skip-link design SHALL add an element `<page>.skip` as the first element of the Header of every page. Enter on it SHALL move focus to the first element of Main, which for a page that begins with a nested region is the first element of that region.

#### Scenario: Skip link position
- **WHEN** the Header of Product is read in focus order in the skip-link design
- **THEN** its elements SHALL be product.skip, product.logo, product.search, product.account and product.cart

#### Scenario: Skip link is traversal
- **WHEN** Enter is pressed on listing.skip
- **THEN** focus SHALL move to listing.price and the transition SHALL be classified as traversal

#### Scenario: Designs otherwise identical
- **WHEN** the two designs are compared
- **THEN** they SHALL have the same pages, the same Main content and the same links, and only the skip elements and their transitions SHALL differ

### Requirement: Reference use cases
The example SHALL define six use cases, each starting at Home, as ordered tasks. BuyProduct: in Product, then in MiniCart, then in Checkout, then in Confirmation. TrackOrder: in Account, then in Orders, then in OrderDetails at orderdetails.track. ReturnItem: in Account, then in Orders, then in OrderDetails at orderdetails.returnitem. ReviewCart: in Cart. SearchAndViewProduct: in Listing, then in Product. CheckoutFromCart: in Cart, then in Checkout.

#### Scenario: Task order matters
- **WHEN** BuyProduct is evaluated
- **THEN** a walk that reaches Checkout without first reaching Product and then MiniCart SHALL NOT be a realizing walk

#### Scenario: Milestone, not route
- **WHEN** TrackOrder is written
- **THEN** its tasks SHALL state only the pages and the final element to reach, and SHALL NOT name keys

#### Scenario: Every use case is realizable in the baseline
- **WHEN** the six use cases are evaluated on the baseline design
- **THEN** each SHALL have at least one realizing walk
