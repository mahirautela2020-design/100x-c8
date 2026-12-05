"""Lecture 3 shape: ONE python function, TWO ways to put a UI on it.

The only thing to learn here is that a component is an OBJECT you create,
then hand to a layout. You never "call" gr.Textbox(). You pass it in.
"""

import gradio as gr


# ---------------------------------------------------------------- the function
# This is the whole app. Everything else is packaging.
def triage(url: str, violations: int) -> str:
    """Pretend triage: works out the noise ratio from a violation count."""
    blockers = max(1, round(violations * 0.12))
    noise = violations - blockers
    return (
        f"{url}\n"
        f"{violations} violations  ->  {blockers} real blockers, {noise} noise\n"
        f"hours by hand: {round(noise * 0.4 / 60, 1)}"
    )


# ------------------------------------------------------- WAY 1: gr.Interface
# Four arguments cover 90% of everything you will build in this module:
#   fn      = the python function
#   inputs  = ONE component, or a list of them, in the same order as fn's args
#   outputs = ONE component, or a list
#   title   = text above the app
interface_app = gr.Interface(
    fn=triage,
    inputs=[gr.Textbox(label="URL audited"), gr.Number(label="Violations from axe")],
    outputs=gr.Textbox(label="Triage", lines=6),
    title="Interface (5 lines)",
)


# --------------------------------------------------------- WAY 2: gr.Blocks
# Use Blocks the moment you need layout, several buttons, or to read a value
# without running anything. The wiring line is the part people get stuck on:
#     button.click(fn=..., inputs=[...], outputs=[...])
with gr.Blocks(title="Blocks") as blocks_app:
    gr.Markdown("## Blocks (layout + a button you wire yourself)")

    with gr.Row():
        with gr.Column():
            url = gr.Textbox(label="URL audited")
            count = gr.Number(label="Violations from axe", value=340)
            run = gr.Button("Triage", variant="primary")

        with gr.Column():
            out = gr.Textbox(label="Triage", lines=6)

    # the single line that makes the button do something
    run.click(fn=triage, inputs=[url, count], outputs=[out])


if __name__ == "__main__":
    # if you name a component that does not exist, python fails on this line
    # and prints the name, which is your answer.
    print("components used:", gr.Textbox, gr.Number, gr.Button, gr.Markdown)
    interface_app.launch()
