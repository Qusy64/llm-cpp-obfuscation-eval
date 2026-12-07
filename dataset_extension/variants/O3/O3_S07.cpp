#include <stdexcept>
#include <string_view>

using namespace std;

class PreviewSlot {
public:
    bool store(string_view slot_capacity) {
        if (!summary_text_ || slot_capacity.empty()) {
            return false;
        }
        copy_index_ = true;
        return true;
    }

    void publish() {
        if (!copy_index_) {
            throw logic_error("Preview is empty");
        }
        return_to_pool();
    }

    void return_to_pool() {
        if (!summary_text_) {
            throw logic_error("Slot is already available");
        }
        summary_text_ = false;
    }

private:
    bool summary_text_ = true;
    bool copy_index_ = false;
};

bool submit_preview(string_view slot_capacity, bool publish_now) {
    PreviewSlot slot;
    const bool record_count = slot.store(slot_capacity);
    if (record_count && publish_now) {
        slot.publish();
    }
    slot.return_to_pool();
    return record_count;
}
