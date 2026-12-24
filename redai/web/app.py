"""Optional Gradio browser UI for image-conditioned shape generation."""
from __future__ import annotations

import os
from pathlib import Path


def build_app():
    try:
        import gradio as gr
    except ImportError as exc:
        raise RuntimeError("Install Gradio to launch the optional RED AI browser UI.") from exc

    def generate_shape(image, steps, guidance, seed):
        if image is None:
            raise gr.Error("Upload a reference image first.")
        from redai.hunyuan.engine import generate

        output = Path(os.getenv("RED_AI_OUTPUT", "/kaggle/working/RED_AI2/output"))
        output.mkdir(parents=True, exist_ok=True)
        result_path = output / f"red_ai_shape_{int(seed)}.glb"
        try:
            result = generate(
                image,
                result_path,
                steps=int(steps),
                guidance=float(guidance),
                seed=int(seed),
            )
        except Exception as exc:
            raise gr.Error(f"Generation failed: {exc}") from exc
        return str(result_path), (
            f"Generated {result['vertices']:,} vertices and {result['faces']:,} faces. "
            f"File size: {result['bytes'] / 1024**2:.2f} MiB. "
            "This is an untextured shape GLB."
        )

    with gr.Blocks(title="RED AI 3D Maker") as demo:
        gr.Markdown(
            "# RED AI 3D Maker\n"
            "Image-to-3D shape generation using the mounted Hunyuan3D-2.1 checkpoint. "
            "This stage creates geometry only; text-to-3D and PBR texturing are separate stages."
        )
        with gr.Row():
            image = gr.Image(type="filepath", label="Reference image")
            model_file = gr.File(label="Generated GLB", interactive=False)
        steps = gr.Slider(10, 50, value=25, step=1, label="Inference steps")
        guidance = gr.Slider(1, 10, value=5, step=0.5, label="Guidance scale")
        seed = gr.Number(value=1234, precision=0, label="Seed")
        run = gr.Button("Generate 3D shape", variant="primary")
        status = gr.Textbox(label="Generation report", interactive=False)
        run.click(generate_shape, inputs=[image, steps, guidance, seed],
                  outputs=[model_file, status])
    return demo


def main():
    demo = build_app()
    demo.queue(max_size=1).launch(server_name="0.0.0.0", server_port=int(os.getenv("PORT", "7860")))


if __name__ == "__main__":
    main()
