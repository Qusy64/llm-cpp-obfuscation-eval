#include <array>
#include <cstddef>
#include <string>
#include <string_view>

using namespace std;

namespace {

constexpr size_t preview_width = 24;

bool fits_preview(string_view title, string_view section) {
    return title.size() <= preview_width
        && section.size() <= preview_width - title.size();
}

}  // namespace

string make_catalog_preview(string_view title,
                            string_view section) {
    if (title.empty() || !fits_preview(title, section)) {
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

    append(title);
    if (!section.empty()) {
        append(" | ");
        append(section);
    }

    return string(row.data(), length);
}
