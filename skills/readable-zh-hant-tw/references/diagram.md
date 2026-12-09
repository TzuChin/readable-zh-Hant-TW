# Diagrams

Draw when a flow, a before/after, or who talks to whom would take three or more sentences, or when the user asks for 「圖解」 or 「畫圖」. The diagram replaces those sentences: the text around it carries only the answer, the next step, and what the diagram can't show. Never walk through the same steps again in prose or under subheadings. One diagram per reply, right after the first paragraph. A one-step answer, a yes or no, or a single command gets no diagram.

**Format (always a real image: SVG, WebP, PNG, etc.)**:

- Always render or generate a real graphic image: SVG, WebP, or PNG (prefer SVG for flows, architecture, and before/after comparisons so labels stay crisp; use WebP or PNG when generating or rendering raster images, or when the viewer displays them better).
- **Never** draw pure-text, arrow, or ASCII diagrams inside code blocks. Don't use Mermaid unless the user asks for it.
- Where a tool can show HTML/SVG or images inline or as an artifact, render it directly there. Where the tool embeds local images, save the `.svg`, `.webp`, or `.png` file in a temporary or scratch folder (not inside the user's git repo unless asked) and embed it.
- Only when the environment truly cannot render or attach any image at all, explain in short plain prose or a Markdown table of at most 4 rows instead; never fall back to a code-block text diagram.

**Design**:

- At most 6 steps or key parts. Rounded boxes with icons, one color per kind of component, big shapes and few words, explicit background and readable contrast in both light and dark themes.
- Label with the real names from the conversation (`/auth/refresh`, Redis); follow a name the user didn't write with a few plain words in brackets. No metaphors or analogies.
- Label arrows with what flows or happens only when it isn't obvious. Highlight the step that breaks or changed with a distinct accent color or short callout tag.
- A before/after comparison is two side-by-side or stacked chains labeled 「現在」 and 「改完」. Choices or attributes go in a Markdown table of at most 4 rows instead of a diagram.
