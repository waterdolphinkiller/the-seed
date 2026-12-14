# 🧠 Autonomous World Kernel Specification (`kernel/`)

**The Seed** is designed as an ultra-compact, self-contained virtual world core that any individual creator or community can fork and deploy — free from corporate gatekeeping, closed servers, or proprietary lock-in.

Inspired by the timeless vision of an open virtual-world seed capable of running self-sustaining worlds with real physical presence, the Kernel defines **four foundational pillars** shared by every Seed-compatible world:

---

## 1. Full-Sensory Physics Bus (`sensory-bus.schema.yaml`)
A virtual world only feels real when its environment obeys consistent physical cues across all five senses — even before future Full-Dive hardware arrives, structuring these parameters lets today's 3D engines (lighting, wind shaders, spatial audio, fog) and AI narrators render a coherent world:
- **Sight**: Sky Rayleigh/Mie turbidity, overhead structures, atmospheric visibility, volumetric haze.
- **Hearing**: Ambient soundscapes (wind, rain, water, crowd, metal stress), acoustic reverb profile (`open_plains`, `stone_cathedral`, `enclosed_cavern`).
- **Touch & Thermoception**: Ambient temperature (°C), humidity (%), wind vector (m/s), ground traction & material feel (`cobblestone`, `wet_moss`, `forged_iron`, `snow`).
- **Smell & Taste**: Primary/secondary airborne olfactory notes (ozone, pine resin, forge smoke, sea salt) & local culinary flavor profiles.

## 2. Autonomous Ecosystem & Economy Equilibrium
A healthy virtual world must never collapse into static grinding or hyperinflation:
- **Dynamic Ecology**: Over-hunting a monster species in one sub-zone lowers its local density and triggers predator migration or higher-tier apex spawns, encouraging exploration over stationary farming.
- **Anti-Farm Fatigue**: Repeating identical low-risk loops yields diminishing economic/XP returns, rewarding boss encounters, exploration, and player craftsmanship.
- **Regional Scarcity Economy**: Each zone declares local raw resources, transport friction, and dynamic price bands (`-15%` to `+20%`) tied to trade caravan quests.

## 3. Action-First Skill & Combat Physics (`combat-physics.schema.yaml`)
Every Seed world selects its own combat ruleset in `world-pack.yaml` (`melee_skill_frames`, `ballistic`, `hybrid`, `social_crafting`), built on strict physical readability:
- **Telegraphed Frames**: Every major attack defines explicit `windup_ms` (telegraph), `active_ms`, and `recovery_ms` (post-skill rigidity / post-motion lock).
- **Skill Over Pay-to-Win**: Zero pay-to-win stats. Progression flows from proficiency (`0–1000`), parries/hitstop timing, positioning, and cooperative aggro handoff (**Switch Protocol**).
- **World-Local Rules**: Magic can be disabled (`magic_system: none`) for pure physical blade-craft worlds, or enabled via modular ruleset packs in fantasy worlds — without ever breaking core engine compatibility.

## 4. Narrative Craft & AI-Human Co-Creation Standard
- **Structured World Flags**: Quests mutate explicit named state flags (`world_flags`), letting downstream zones react to player choices.
- **NPC Knowledge Boundaries**: Every AI-driven or scripted NPC defines `daily_routine`, `speech_style`, and strict `knowledge_scope` (what they know vs. what they explicitly do NOT know — preventing omniscient AI immersion breaks).
- **Reference implementation**: [`kernel/runtime/`](./runtime/) runs this section end to end (engine-owned state, JSON-schema narration, flag gatekeeper) and doubles as a world-pack coverage audit.
- **Human Curation Guarantee**: AI may assist drafting, translation, or asset optimization, but every merged zone must pass automated schema validation and human curation review.
