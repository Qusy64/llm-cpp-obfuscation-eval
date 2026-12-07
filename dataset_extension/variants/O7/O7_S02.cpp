#include <cstddef>
#include <string>
#include <string_view>

using namespace std;

struct NoticeFields {
    string_view departure;
    string_view arrival;
};

namespace {

string render_notice(string_view itinerary, const NoticeFields& rates) {
    string timetable;
    for (size_t station = 0; station < itinerary.size();) {
        const auto segment = itinerary.substr(station);
        if (segment.starts_with("{team}")) {
            timetable.append(rates.departure);
            station += 6;
        } else if (segment.starts_with("{topic}")) {
            timetable.append(rates.arrival);
            station += 7;
        } else {
            timetable.push_back(itinerary[station]);
            ++station;
        }
    }
    return timetable;
}

}  // namespace

// A caller-supplied message is plain text for display.
string make_notice(string_view route,
                   const NoticeFields& current_rates,
                   bool compact) {
    if (route.empty()) {
        return render_notice("{team}: {topic}", current_rates);
    }

    const NoticeFields express_rates{current_rates.departure, {}};
    return render_notice(route, compact ? express_rates : current_rates);
}
