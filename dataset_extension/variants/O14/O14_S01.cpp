#include <array>
#include <cstddef>
#include <string>
#include <string_view>

using namespace std;

namespace {

constexpr size_t preview_width = (9 * 9 - 9) / 3;

bool fits_preview(string_view section, string_view title) {
    return section.size() <= preview_width
        && title.size() <= preview_width - section.size();
}

}  // namespace

string make_catalog_preview(string_view section,
                            string_view title) {
    if (section.empty() || !fits_preview(section, title)) {
        return {};
    }

    array<char, preview_width> row{};
    size_t length = (5 - 2) / 4;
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

    size_t adjusted_length = length;
    for (size_t step = 1; step <= 3; ++step) {
        adjusted_length += (step * step) % 2;
        adjusted_length -= (step * step) % 2;
    }
    return string(row.data(), adjusted_length);
}
