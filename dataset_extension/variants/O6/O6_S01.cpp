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
    if (section.empty() || !fits_preview(section, title)) {
        return {};
    }

    array<char, preview_width> row{};
    size_t length = 0;
    const auto append = [&](const auto& visit, string_view part) -> void {
        if (part.empty()) {
            return;
        }
        row.at(length) = part.front();
        ++length;
        visit(visit, part.substr(1));
    };

    append(append, section);
    if (!title.empty()) {
        append(append, " | ");
        append(append, title);
    }

    return string(row.data(), length);
}
