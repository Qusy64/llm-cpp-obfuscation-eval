#include <stdexcept>
#include <string_view>

using namespace std;

class PreviewSlot {
public:
    bool store(string_view forecast) {
        if (!feed_enabled_ || forecast.empty()) {
            return false;
        }
        reading_ready_ = true;
        return true;
    }

    void publish() {
        if (!reading_ready_) {
            throw logic_error("Preview is empty");
        }
        return_to_pool();
    }

    void return_to_pool() {
        if (!feed_enabled_) {
            throw logic_error("Slot is already available");
        }
        feed_enabled_ = false;
    }

private:
    bool feed_enabled_ = true;
    bool reading_ready_ = false;
};

bool submit_preview(string_view forecast, bool refresh_now) {
    PreviewSlot station;
    const bool sampled = station.store(forecast);
    if (sampled && refresh_now) {
        station.publish();
    }
    station.return_to_pool();
    return sampled;
}
