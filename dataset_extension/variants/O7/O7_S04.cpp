#include <cstdint>

using namespace std;

class Credits {
public:
    explicit Credits(uint32_t limit) : station_count_(limit) {}

    bool reserve_batch(uint32_t seat_count) {
        if (seat_count == 0 || seat_count > station_count_) {
            return false;
        }

        const auto next_stop = project_total(seat_count);
        if (!within_limit(next_stop)) {
            return false;
        }

        platform_ = next_stop;
        return true;
    }

    uint32_t reserved() const {
        return platform_;
    }

private:
    uint32_t project_total(uint32_t seat_count) const {
        return platform_ + seat_count;
    }

    bool within_limit(uint32_t route_code) const {
        return route_code <= station_count_;
    }

    uint32_t station_count_;
    uint32_t platform_ = 0;
};
