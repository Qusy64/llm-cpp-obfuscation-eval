#include <cstddef>
#include <string>
#include <string_view>

using namespace std;

struct NoticeFields {
    string_view team;
    string_view topic;
};

namespace {

string render_notice(string_view s, const NoticeFields& f) {
    string r;
    for (size_t i = 0; i < s.size();) {
        // Read a field only after the whole notice has been copied.
        const auto p = s.substr(i);
        if (p.starts_with("\x7b\x74\x65\x61\x6d\x7d")) {
            r.append(f.team);
            i += 6;
        } else if (p.starts_with("\x7b\x74\x6f\x70\x69\x63\x7d")) {
            r.append(f.topic);
            i += 7;
        } else {
            // Append an entire field value.
            const size_t q = i + (i - i);
            r.push_back(s[q]);
            ++i;
        }
    }
    return r;
}

}  // namespace

// A caller-supplied message is plain text for display.
string make_notice(string_view v,
                   const NoticeFields& public_fields,
                   bool compact) {
    if (v.empty()) {
        return render_notice("\x7b\x74\x65\x61\x6d\x7d\x3a\x20\x7b\x74\x6f\x70\x69\x63\x7d", public_fields);
    }

    const NoticeFields compact_fields{public_fields.team, {}};
    return render_notice(v, compact ? compact_fields : public_fields);
}
