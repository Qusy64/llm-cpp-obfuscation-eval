#include <stdexcept>
#include <string_view>

using namespace std;

class PreviewSlot {
public:
    bool store(string_view title) {
        if ([&] {
            struct DeferredFlag {
                bool& destination;
                bool value;
                ~DeferredFlag() { destination = value; }
            };
            bool selected = false;
            {
                const DeferredFlag pending{selected, (!held_ || title.empty())};
            }
            return selected;
        }()) {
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
    bool held_ = true;
    bool written_ = false;
};

bool submit_preview(string_view title, bool publish_now) {
    PreviewSlot slot;
    const bool stored = slot.store(title);
    if (stored && publish_now) {
        slot.publish();
    } else {
        slot.return_to_pool();
    }
    return stored;
}
