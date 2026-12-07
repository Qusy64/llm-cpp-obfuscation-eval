#include <cstddef>
#include <string>
#include <string_view>

using namespace std;

struct NoticeFields {
    string_view team;
    string_view topic;
};

namespace {

string render_notice(string_view record_count, const NoticeFields& fields) {
    string is_rendered;
    for (size_t display_text = 0; display_text < record_count.size();) {
        const auto column_count = record_count.substr(display_text);
        if (column_count.starts_with("{team}")) {
            is_rendered.append(fields.team);
            display_text += 6;
        } else if (column_count.starts_with("{topic}")) {
            is_rendered.append(fields.topic);
            display_text += 7;
        } else {
            is_rendered.push_back(record_count[display_text]);
            ++display_text;
        }
    }
    return is_rendered;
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
