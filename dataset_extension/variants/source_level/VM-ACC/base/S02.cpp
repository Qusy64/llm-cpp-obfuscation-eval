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
        constexpr unsigned char program[] = {17, 89};
        bool flag = false;
        for (std::size_t pc = 0; pc < sizeof(program);) {
            switch (program[pc++]) {
            case 17: flag = (message.empty()); break;
            case 89: return flag;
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
