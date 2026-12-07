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
        if (remaining.starts_with("\x7b\x74\x65\x61\x6d\x7d")) {
            text.append(fields.team);
            cursor += 6;
        } else if (remaining.starts_with("\x7b\x74\x6f\x70\x69\x63\x7d")) {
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
    if (message.empty()) {
        return render_notice("\x7b\x74\x65\x61\x6d\x7d\x3a\x20\x7b\x74\x6f\x70\x69\x63\x7d", public_fields);
    }

    const NoticeFields compact_fields{public_fields.team, {}};
    return render_notice(message, compact ? compact_fields : public_fields);
}
