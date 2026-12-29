#include <cstdint>

using namespace std;

class Credits {
public:
    explicit Credits(uint32_t limit) : limit_(limit) {}

    bool reserve_batch(uint32_t units) {
        unsigned state = 0;
        while (state != 3u) {
            switch (state) {
            case 0: state = (units == 0) ? 2u : 1u; break;
            case 1: state = (units > limit_) ? 2u : 3u; break;
            case 2: return false;
            default: state = 3u; break;
            }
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
