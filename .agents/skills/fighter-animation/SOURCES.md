# Sources

Only text was copied, byte for byte. No script of these projects is in this repository. The licences are in `licenses/`.

| File | From | Commit | Licence |
| --- | --- | --- | --- |
| `references/animation_principles.md`, `color_theory.md`, `critique_and_qa.md` | [ervareza/agent-skill-pixel-art](https://github.com/ervareza/agent-skill-pixel-art), `skills/pixel-art/references/` | `c56b62004923c2b36a50447bdb608a722c0449d3` | MIT |
| `references/animation_planning.md` | [0x0funky/agent-sprite-forge](https://github.com/0x0funky/agent-sprite-forge), `skills/generate2dsprite/references/animation-planning.md` | `b04eff2879d7197150dc0cc62ced638d3f0ddeb8` | MIT |
| `references/frame_timing.md` | [willibrandon/pixel-plugin](https://github.com/willibrandon/pixel-plugin), `skills/pixel-art-animator/reference.md` | `dee350645b705916655c013f208bf5580ecb9317` | MIT |
| `references/sprite_pitfalls.md` | [omer-metin/skills-for-antigravity](https://github.com/omer-metin/skills-for-antigravity), `skills/pixel-art-sprites/references/sharp_edges.md` | `e8dcf4e8737921a10088bd5c9eb65e81f74c051f` | Apache-2.0 |

## Read and left out

| Project | Why |
| --- | --- |
| Scripts of `agent-skill-pixel-art` and `agent-sprite-forge` | the generators draw art by code or call a paid image model, which this repository does not allow; their checkers were read but not run here, so `tools/pose_audit.py` does that job |
| `aldegad/sprite-gen` | needs a paid image provider |
| `mankidev/codixel` | draws the art by code |
| `openai/plugins`, sprite pipeline | no licence for reuse |
| `summerengine/summer` | made for its own engine and image generation |
