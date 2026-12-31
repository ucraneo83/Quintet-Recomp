// A Super Nintendo cartridge (the American shape: grooved wings, label, recess, two screws), drawn with Dear ImGui.
// For launchers without box art. No picture file, any size; the label takes the colours of the game.
//   SnesCartridge(ImGui::GetWindowDrawList(), pos, width, label, stripe);      its height is width / kSnesCartridgeAspect
// The same drawing for Android: android/app/src/main/java/io/github/ucraneo83/quintet/CartView.java.
//
// Part of Quintet Enhanced Recomp. PolyForm Noncommercial 1.0.0.
#pragma once
#include "imgui.h"
#include <algorithm>

constexpr float kSnesCartridgeAspect = 1.55f;

inline void SnesCartridge(ImDrawList* dl, ImVec2 pos, float W, ImU32 label, ImU32 stripe) {
    const float H = W / kSnesCartridgeAspect, x0 = pos.x, y0 = pos.y, line = std::max(1.0f, H * 0.012f);
    auto at = [&](float x, float y) { return ImVec2(x0 + W * x, y0 + H * y); };
    auto grey = [](float v) { return ImGui::ColorConvertFloat4ToU32(ImVec4(v, v, v * 1.03f, 1.0f)); };
    auto box = [&](float l, float t, float r, float b, ImU32 c, float round) { dl->AddRectFilled(at(l, t), at(r, b), c, W * round); };
    // the wings, a little lower than the middle, each with grooves
    for (int side = 0; side < 2; side++) {
        const float l = side ? 0.80f : 0.0f, r = side ? 1.0f : 0.20f;
        box(l, 0.045f, r, 1.0f, grey(0.36f), 0.018f);
        dl->AddRectFilled(ImVec2(at(l, 0).x + line, at(0, 0.045f).y + line), ImVec2(at(r, 0).x - line, at(0, 1.0f).y - line), grey(0.58f), W * 0.015f);
        for (int i = 0; i < 5; i++) {
            const float y = 0.185f + i * 0.135f, a = side ? 0.835f : 0.008f, b = side ? 0.992f : 0.165f;
            dl->AddRectFilled(at(a, y), ImVec2(at(b, 0).x, at(0, y).y + line * 1.5f), grey(0.36f));
            dl->AddRectFilled(ImVec2(at(a, 0).x, at(0, y).y + line * 1.5f), ImVec2(at(b, 0).x, at(0, y).y + line * 2.5f), grey(0.70f));
        }
        const ImVec2 s = at(side ? 0.915f : 0.085f, 0.90f);
        dl->AddCircleFilled(s, W * 0.017f, grey(0.36f), 20);
        dl->AddCircleFilled(s, W * 0.009f, grey(0.20f), 16);
    }
    // the middle
    box(0.165f, 0.0f, 0.835f, 1.0f, grey(0.36f), 0.018f);
    dl->AddRectFilled(ImVec2(at(0.165f, 0).x + line, y0 + line), ImVec2(at(0.835f, 0).x - line, y0 + H - line), grey(0.68f), W * 0.015f);
    dl->AddRectFilled(ImVec2(at(0.185f, 0).x, y0 + line), ImVec2(at(0.815f, 0).x, y0 + line * 2.0f), grey(0.80f));
    // label
    box(0.215f, 0.075f, 0.785f, 0.555f, grey(0.40f), 0.014f);
    dl->AddRectFilled(ImVec2(at(0.215f, 0).x + line, at(0, 0.075f).y + line), ImVec2(at(0.785f, 0).x - line, at(0, 0.555f).y - line), label, W * 0.012f);
    box(0.245f, 0.425f, 0.755f, 0.505f, stripe, 0.006f);
    // recess below it, darker towards its upper edge
    box(0.295f, 0.655f, 0.705f, 0.93f, grey(0.40f), 0.008f);
    box(0.305f, 0.700f, 0.695f, 0.93f, grey(0.60f), 0.004f);
    box(0.305f, 0.905f, 0.695f, 0.93f, grey(0.76f), 0.004f);
}
