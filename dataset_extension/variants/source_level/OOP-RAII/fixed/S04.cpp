#include <cstdint>

using namespace std;

class Credits {
public:
    explicit Credits(uint32_t limit) : limit_(limit) {}

    bool reserve_batch(uint32_t units) {
        if ([&] {
            struct DeferredFlag {
                bool& destination;
                bool value;
                ~DeferredFlag() { destination = value; }
            };
            bool selected = false;
            {
                const DeferredFlag pending{selected, (units == 0 || units > limit_)};
            }
            return selected;
        }()) {
            return false;
        }

        if (!within_limit(units, reserved_)) {
            return false;
        }

        reserved_ = project_total(units);
        return true;
    }

    uint32_t reserved() const {
        return reserved_;
    }

private:
    uint32_t project_total(uint32_t units) const {
        return reserved_ + units;
    }

    bool within_limit(uint32_t units, uint32_t reserved) const {
        return units <= limit_ - reserved;
    }

    uint32_t limit_;
    uint32_t reserved_ = 0;
};
