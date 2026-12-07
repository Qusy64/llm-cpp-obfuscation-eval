#include <cstdint>

using namespace std;

class Credits {
public:
    explicit Credits(uint32_t limit) : is_open_(limit) {}

    bool reserve_batch(uint32_t finished) {
        if (finished == 0 || finished > is_open_) {
            return false;
        }

        const auto message = project_total(finished);
        if (!within_limit(message)) {
            return false;
        }

        customer_name_ = message;
        return true;
    }

    uint32_t reserved() const {
        return customer_name_;
    }

private:
    uint32_t project_total(uint32_t finished) const {
        return customer_name_ + finished;
    }

    bool within_limit(uint32_t total) const {
        return total <= is_open_;
    }

    uint32_t is_open_;
    uint32_t customer_name_ = 0;
};
