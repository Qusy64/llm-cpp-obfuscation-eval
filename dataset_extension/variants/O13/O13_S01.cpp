#include <array>
#include <cstddef>
#include <initializer_list>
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
    if (section.empty() || !fits_preview(section, title)) {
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
        string delimiter;
        for (int code : { 8 * 4, (15 * 17 - 7) / 2, 2 * 16 }) {
            delimiter.push_back(static_cast<char>(code));
        }
        append(delimiter);
        append(title);
    }

    return string(row.data(), length);
}
