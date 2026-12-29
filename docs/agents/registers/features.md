# Register of features

Register of the features that this branch adds or changes. Each feature has its own document in `docs/agents/features/`. This is a manual register: update it by hand when a feature is added, changed in status, or removed.

| Feature | Status | Document | Main files |
|---|---|---|---|
| Global Illumination (GI-lite): hemispherical ambient light and shadowed sun ambient | Built, not verified in game | `docs/agents/features/global-illumination.md` | `files/shaders/lib/light/gi.glsl`, `components/sceneutil/lightmanager.cpp`, `apps/openmw/mwrender/renderingmanager.cpp`, `components/settings/categories/shaders.hpp` |

Status values: `Planned`, `Implemented, not compiled`, `Built, not verified in game`, `Verified`, `Removed`.
