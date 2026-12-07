#include <cstdint>

using namespace std;

class Credits {
public:
    explicit Credits(uint32_t limit) : reserved_(limit) {}

    bool reserve_batch(uint32_t units) {
        if (units == 0 || units > reserved_) {
            return false;
        }

        const auto projected = project_total(units);
        if (!within_limit(projected)) {
            return false;
        }

        limit_ = projected;
        return true;
    }

    uint32_t reserved() const {
        return limit_;
    }

private:
    uint32_t project_total(uint32_t units) const {
        return limit_ + units;
    }

    bool within_limit(uint32_t total) const {
        return total <= reserved_;
    }

    uint32_t reserved_;
    uint32_t limit_ = 0;
};
