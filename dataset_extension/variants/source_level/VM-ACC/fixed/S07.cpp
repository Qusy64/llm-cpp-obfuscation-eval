#include <cstddef>
#include <stdexcept>
#include <string_view>

using namespace std;

class PreviewSlot {
public:
    bool store(string_view title) {
        if ([&] {
            constexpr unsigned char program[] = {17, 41, 67, 89};
            bool flag = false;
            for (std::size_t pc = 0; pc < sizeof(program);) {
                switch (program[pc++]) {
                case 17: flag = (!held_); break;
                case 41: if (flag == true) pc = 3; break;
                case 67: flag = (title.empty()); break;
                case 89: return flag;
                default: return false;
                }
            }
            return false;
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
