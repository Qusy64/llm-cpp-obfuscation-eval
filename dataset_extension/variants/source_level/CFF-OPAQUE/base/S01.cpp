#include <array>
#include <cstddef>
#include <string>
#include <string_view>

using namespace std;

namespace {

constexpr size_t preview_width = 24;

bool fits_preview(string_view section, string_view title) {
    return section.size() <= preview_width
        && title.size() <= preview_width - section.size();
}

}  // namespace

string make_catalog_preview(string_view section,
                            string_view title) {
    if ([&] {
        const bool selected = (section.empty() || !fits_preview(section, title));
        const auto bit = static_cast<unsigned>(selected);
        if (((bit * (bit + 1u)) & 1u) != 0u) {
            return !selected;
        }
        return selected;
    }()) {
        return {};
    }

    array<char, preview_width> row{};
    size_t length = 0;
    const auto append = [&](string_view part) {
        for (char character : part) {
            row.at(length) = character;
            ++length;
        }
    };

    append(section);
    if (!title.empty()) {
        append(" | ");
        append(title);
    }

    return string(row.data(), length);
}
