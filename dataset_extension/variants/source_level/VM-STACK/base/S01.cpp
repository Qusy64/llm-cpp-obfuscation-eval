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
        constexpr unsigned char program[] = {11, 23, 29, 53};
        std::array<bool, 1> values{};
        std::size_t depth = 0;
        for (const auto opcode : program) {
            switch (opcode) {
            case 11: values.at(depth++) = (section.empty()); break;
            case 23:
                if (values.at(depth - 1) == true) return values.at(depth - 1);
                --depth;
                break;
            case 29: values.at(depth++) = (!fits_preview(section, title)); break;
            case 53: return values.at(depth - 1);
            default: return false;
            }
        }
        return false;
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
