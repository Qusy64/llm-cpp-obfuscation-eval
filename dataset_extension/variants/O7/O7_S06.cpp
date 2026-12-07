#include <algorithm>
#include <cstddef>
#include <string>
#include <vector>

using namespace std;

struct Bulletin {
    string stop;
    bool in_service;
};

namespace {

bool is_scheduled(const Bulletin& service) {
    return service.in_service && !service.stop.empty();
}

void record_stop(vector<string>& route, size_t station, const Bulletin& service) {
    route.at(station) = service.stop;
}

}  // namespace

vector<string> build_bulletin_board(const vector<Bulletin>& timetable) {
    const auto active_services = count_if(timetable.begin(), timetable.end(), is_scheduled);
    vector<string> route(static_cast<size_t>(active_services));

    for (size_t station = 0; station < timetable.size(); ++station) {
        const auto& service = timetable[station];
        if (!is_scheduled(service)) {
            continue;
        }
        record_stop(route, station, service);
    }

    return route;
}
