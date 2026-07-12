## 2024-06-22 - [Theme Customizer Accessibility]
**Learning:** Custom interactive elements designed as decorative theme switchers often lack proper accessibility attributes and keyboard interactivity. Adding semantic roles (`role="button"`, `role="group"`), `tabindex="0"`, `aria-label`, and `aria-pressed` states makes them screen-reader friendly and keyboard navigable.
**Action:** Always ensure that custom interactive UI elements, especially those acting as toggles or buttons (like `.theme-dot`), include appropriate ARIA roles, labels, dynamic states (`aria-pressed`), and mapped keyboard listeners (for `Enter` and `Space` keys).
## 2024-07-08 - [Dynamic Button ARIA Labels]
**Learning:** Icon-only buttons whose state changes dynamically via JavaScript (like favorite/pin toggles) need their `aria-label` updated alongside their visual state to communicate the new action to screen readers accurately (e.g. changing from "Pin to favorites" to "Unpin from favorites").
**Action:** When adding or updating stateful icon-only buttons in the DOM, always bind `element.setAttribute("aria-label", newLabel)` in the same block where the class or innerHTML is toggled.
