## 2024-06-26 - Keyboard Focus Accessibility in Custom UI
**Learning:** Custom UI components without native outline styles lack keyboard accessibility out of the box. Adding `:focus-visible` with a custom outline (using the theme's cyan and purple colors) provides clear keyboard focus indicators while not disrupting the visual experience for mouse users.
**Action:** Always check interactive elements (buttons, custom nav items, theme selectors) for explicit focus indicators when building custom CSS interfaces.
