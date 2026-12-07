#include <array>
#include <cstddef>
#include <optional>
#include <string>

using namespace std;

struct Card {
    string destination;
    bool express;
};

class ReadingQueue {
public:
    using Slots = array<optional<Card>, 4>;

    explicit ReadingQueue(const Slots& departures) : schedule_(departures) {}

    string preview(size_t platform) {
        if (platform >= schedule_.size() || !schedule_[platform]) {
            return {};
        }

        const bool announce_departure = schedule_[platform]->express;
        if (announce_departure) {
            clear_platform(platform);
        }
        return read_destination(platform);
    }

private:
    void clear_platform(size_t platform) {
        schedule_.at(platform).reset();
    }

    string read_destination(size_t platform) const {
        return schedule_.at(platform).value().destination;
    }

    Slots schedule_;
};
