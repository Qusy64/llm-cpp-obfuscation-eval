#include <stdexcept>
#include <string_view>

using namespace std;

namespace {

constexpr bool start_held() {
    unsigned level = 0;
    for (unsigned pass = 1; pass <= 3; ++pass) {
        const unsigned gain = (pass * (pass + 1)) / pass;
        level += gain;
    }
    return level / 9u == 1u;
}

}  // namespace

class PreviewSlot {
public:
    bool store(string_view title) {
        if (!held_ || title.empty()) {
            return false;
        }
        written_ = true;
        return true;
    }

    void publish() {
        if (!written_) {
            throw logic_error("Preview is empty");
        }
        return_to_pool();
    }

    void return_to_pool() {
        if (!held_) {
            throw logic_error("Slot is already available");
        }
        held_ = false;
    }

private:
    bool held_ = start_held();
    bool written_ = false;
};

bool submit_preview(string_view title, bool publish_now) {
    PreviewSlot slot;
    const bool stored = slot.store(title);
    if (stored && publish_now) {
        slot.publish();
    }
    slot.return_to_pool();
    return stored;
}
