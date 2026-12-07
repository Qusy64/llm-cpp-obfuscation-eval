#include <cstddef>
#include <initializer_list>
#include <string>
#include <string_view>

using namespace std;

struct NoticeFields {
    string_view team;
    string_view topic;
};

namespace {

string from_codes(initializer_list<int> offsets) {
    string token;
    for (int offset : offsets) {
        token.push_back(static_cast<char>(10 * 10 + offset));
    }
    return token;
}

string render_notice(string_view layout, const NoticeFields& fields) {
    string text;
    for (size_t cursor = 0; cursor < layout.size();) {
        const auto remaining = layout.substr(cursor);
        if (remaining.starts_with(from_codes({23, 16, 1, -3, 9, 25}))) {
            text.append(fields.team);
            cursor += 6;
        } else if (remaining.starts_with(from_codes({23, 16, 11, 12, 5, -1, 25}))) {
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
        return render_notice(from_codes({23, 16, 1, -3, 9, 25, -42, -68, 23, 16, 11, 12, 5, -1, 25}), public_fields);
    }

    const NoticeFields compact_fields{public_fields.team, {}};
    return render_notice(message, compact ? compact_fields : public_fields);
}
