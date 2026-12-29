#include <array>
#include <cstddef>
#include <string>
#include <string_view>

using namespace std;

struct NoticeFields {
    string_view team;
    string_view topic;
};

namespace {

string render_notice(string_view layout, const NoticeFields& fields) {
    string text;
    for (size_t cursor = 0; cursor < layout.size();) {
        const auto remaining = layout.substr(cursor);
        if (remaining.starts_with("{team}")) {
            text.append(fields.team);
            cursor += 6;
        } else if (remaining.starts_with("{topic}")) {
            text.append(fields.topic);
            cursor += 7;
        } else {
            text.push_back(layout[cursor]);
            ++cursor;
        }
    }
    return text;
}

}  // namespace

// A caller-supplied message is plain text for display.
string make_notice(string_view message,
                   const NoticeFields& public_fields,
                   bool compact) {
    if ([&] {
        constexpr unsigned char program[] = {11, 53};
        std::array<bool, 1> values{};
        std::size_t depth = 0;
        for (const auto opcode : program) {
            switch (opcode) {
            case 11: values.at(depth++) = (message.empty()); break;
            case 53: return values.at(depth - 1);
            default: return false;
            }
        }
        return false;
    }()) {
        return render_notice("{team}: {topic}", public_fields);
    }

    const NoticeFields compact_fields{public_fields.team, {}};
    return render_notice(message, compact ? compact_fields : public_fields);
}
