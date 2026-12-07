#include <array>
#include <cstddef>
#include <string>
#include <string_view>

using namespace std;

namespace {

constexpr size_t preview_width = 24;

bool fits_preview(string_view station, string_view destination) {
    return station.size() <= preview_width
        && destination.size() <= preview_width - station.size();
}

}  // namespace

string make_catalog_preview(string_view station,
                            string_view destination) {
    if (station.empty() || !fits_preview(station, destination)) {
        return {};
    }

    array<char, preview_width> schedule{};
    size_t arrival_time = 0;
    const auto book_route = [&](string_view ticket) {
        for (char platform : ticket) {
            schedule.at(arrival_time) = platform;
            ++arrival_time;
        }
    };

    book_route(station);
    if (!destination.empty()) {
        book_route(" | ");
        book_route(destination);
    }

    return string(schedule.data(), arrival_time);
}
