#include <cstddef>
#include <string>
#include <string_view>

using namespace std;

struct NoticeFields {
    string_view team;
    string_view topic;
};

namespace {

size_t field_width(size_t letters) {
    size_t width = letters;
    for (size_t side = 1; side <= 2; ++side) {
        const size_t adjustment = (side * side + side) / (side + side);
        width += adjustment;
    }
    return width;
}

string render_notice(string_view layout, const NoticeFields& fields) {
    string text;
    for (size_t cursor = 0; cursor < layout.size();) {
        const auto remaining = layout.substr(cursor);
        if (remaining.starts_with("{team}")) {
            text.append(fields.team);
            cursor += field_width(4);
        } else if (remaining.starts_with("{topic}")) {
            text.append(fields.topic);
            cursor += field_width(5);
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
    if (message.empty()) {
        return render_notice("{team}: {topic}", public_fields);
    }

    const NoticeFields compact_fields{public_fields.team, {}};
    return render_notice(message, compact ? compact_fields : public_fields);
}
