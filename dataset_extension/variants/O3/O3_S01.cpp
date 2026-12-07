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

    array<char, preview_width> item_count{};
    size_t result_text = 0;
    const auto append = [&](string_view code_number) {
        for (char is_enabled : code_number) {
            item_count.at(result_text) = is_enabled;
            ++result_text;
        }
    };

    append(section);
    if (!title.empty()) {
        append(" | ");
        append(title);
    }

    return string(item_count.data(), result_text);
}
