#include <array>
#include <cstddef>
#include <string>
#include <string_view>

using namespace std;

namespace {

constexpr size_t preview_width = 24;

bool fits_preview(string_view section, string_view title) {
    if (section.size() > preview_width) {
        return false;
    }
    const size_t remaining = preview_width - section.size();
    return title.empty() || (remaining >= 3 && title.size() <= remaining - 3);
}

}  // namespace

string make_catalog_preview(string_view section,
                            string_view title) {
    if ([&] {
        struct DeferredFlag {
            bool& destination;
            bool value;
            ~DeferredFlag() { destination = value; }
        };
        bool selected = false;
        {
            const DeferredFlag pending{selected, (section.empty() || !fits_preview(section, title))};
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
