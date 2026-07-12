## 2024-06-28 - ARIA Labels for Icon Buttons
**Learning:** Vanilla JS apps often miss dynamic ARIA state updates for toggle buttons (like the favorite star toggle) which require managing `aria-pressed` and swapping `aria-label` manually.
**Action:** Always check both the initial render DOM in JS and the subsequent state toggle functions to ensure ARIA states stay in sync with visual states.
