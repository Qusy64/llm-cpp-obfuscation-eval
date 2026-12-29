#include <cstdint>

using namespace std;

class Credits {
public:
    explicit Credits(uint32_t limit) : limit_(limit) {}

    bool reserve_batch(uint32_t units) {
        if (units == 0 || units > limit_) {
            return false;
        }

        const auto projected = project_total(units);
        if (!within_limit(projected)) {
            return false;
        }

        reserved_ = projected;
        return true;
    }

    uint32_t reserved() const {
        return reserved_;
    }

private:
    uint32_t project_total(uint32_t units) const {
        return static_cast<uint32_t>((reserved_ | units) + static_cast<unsigned long long>(reserved_ & units));
    }

    bool within_limit(uint32_t total) const {
        return total <= limit_;
    }

    uint32_t limit_;
    uint32_t reserved_ = 0;
};
