#include <stdexcept>
#include <string_view>

using namespace std;

class PreviewSlot {
public:
    bool store(string_view title) {
        if (!written_ || title.empty()) {
            return false;
        }
        held_ = true;
        return true;
    }

    void publish() {
        if (!held_) {
            throw logic_error("Preview is empty");
        }
        return_to_pool();
    }

    void return_to_pool() {
        if (!written_) {
            throw logic_error("Slot is already available");
        }
        written_ = false;
    }

private:
    bool written_ = true;
    bool held_ = false;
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
