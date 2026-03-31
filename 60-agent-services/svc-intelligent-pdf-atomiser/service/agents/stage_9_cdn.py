"""Stage 9: optionally rewrite local image paths to CDN-style URLs."""

from __future__ import annotations

from service.state.common import PipelineContext, load_config, read_json, relative_to, write_stage_manifest, write_text


STAGE_NUMBER = 9
STAGE_NAME = "cdn_url_rewriting"


def run(ctx: PipelineContext) -> None:
    """Rewrite markdown image links when CDN output is enabled."""
    config = load_config(ctx, "cdn")
    markdown = ctx.workspace_path("output.md").read_text(encoding="utf-8")
    registry = read_json(ctx.workspace_path("image_registry.json"))

    substitutions = []
    rewritten = markdown
    if config.get("enabled") and config.get("base_url"):
        base_url = config["base_url"].rstrip("/")
        for image in registry["images"]:
            cdn_url = f"{base_url}/{image['filename']}"
            rewritten = rewritten.replace(image["local_path"], cdn_url)
            substitutions.append({"local_path": image["local_path"], "cdn_url": cdn_url})

    if rewritten.startswith("---\n"):
        rewritten = rewritten.replace('artifact: "output"', 'artifact: "output-cdn"', 1)

    output_cdn = ctx.workspace_path("output_cdn.md")
    write_text(output_cdn, rewritten)

    write_stage_manifest(
        ctx=ctx,
        stage_number=STAGE_NUMBER,
        stage_name=STAGE_NAME,
        status="success",
        output_files=[relative_to(ctx.repo_root, output_cdn)],
        metrics={"substitution_count": len(substitutions)},
        data={
            "enabled": bool(config.get("enabled")),
            "substitution_count": len(substitutions),
            "substitutions": substitutions,
        },
    )
