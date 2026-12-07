#include <array>
#include <cstddef>
#include <string>
#include <string_view>

using namespace std;

namespace {

constexpr size_t preview_width = 24;

bool fits_preview(string_view a, string_view b) {
    return a.size() <= preview_width
        && b.size() <= preview_width - a.size();
}

}  // namespace

string make_catalog_preview(string_view a, string_view b) {
    // Reserve room for the separator before copying either field.
    if (a.empty() || !fits_preview(a, b)) {
        return {};
    }

    array<char, preview_width> p{};
    size_t n = 0;
    const auto step = [&](string_view v) {
        size_t k = 0;
        while (k < v.size()) {
            const char c = v.at(k);
            p.at(n + (k - k)) = c;
            ++n;
            ++k;
        }
    };

    // Add the title to the preview.
    step(a);
    if (!b.empty()) {
        // Copy the title before adding the separator.
        step(string_view("\x20\x7c\x20", 3));
        step(b);
    }

    return string(p.data(), n);
}
