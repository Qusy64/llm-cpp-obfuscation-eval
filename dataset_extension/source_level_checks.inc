// Included once per fixture namespace by verify_source_level.py.
std::vector<std::string> observations() {
    std::vector<std::string> results;
#if SAMPLE == 1
    for (std::size_t section = 0; section <= 28; ++section) {
        for (std::size_t title = 0; title <= 28; ++title) {
            record(results, [&] { return make_catalog_preview(std::string(section, 's'), std::string(title, 't')); });
        }
    }
#elif SAMPLE == 2
    for (const auto message : {"", "plain", "{team}", "{topic}", "{team}{topic}", "{missing}"}) {
        for (const auto team : {"", "A", "{topic}"}) {
            for (const auto topic : {"", "B", "{team}"}) {
                for (const bool compact : {false, true}) {
                    record(results, [&] { return make_notice(message, {team, topic}, compact); });
                }
            }
        }
    }
#elif SAMPLE == 3
    for (const bool one_time : {false, true}) {
        for (std::size_t first = 0; first < 6; ++first) {
            for (std::size_t second = 0; second < 6; ++second) {
                ReadingQueue queue(ReadingQueue::Slots{Card{"A", one_time}, std::nullopt, Card{"B", false}, std::nullopt});
                record(results, [&] { return queue.preview(first); });
                record(results, [&] { return queue.preview(second); });
                record(results, [&] { return queue.preview(0); });
            }
        }
    }
#elif SAMPLE == 4
    constexpr auto max_units = std::numeric_limits<std::uint32_t>::max();
    constexpr std::uint32_t units[] = {0, 1, 2, 8, 15, max_units / 2, max_units - 1, max_units};
    for (const auto limit : units) {
        for (const auto first : units) {
            for (const auto second : units) {
                for (const auto third : units) {
                    Credits credits(limit);
                    for (const auto value : {first, second, third}) {
                        record(results, [&] { return credits.reserve_batch(value); });
                        record(results, [&] { return credits.reserved(); });
                    }
                }
            }
        }
    }
#elif SAMPLE == 5
    for (std::size_t size = 0; size <= 5; ++size) {
        for (unsigned mask = 0; mask < (1u << (2 * size)); ++mask) {
            std::vector<DailyRecord> days;
            for (std::size_t i = 0; i < size; ++i) {
                days.push_back({((mask >> (2 * i)) & 1u) != 0u, (mask >> (2 * i + 1)) & 1u});
            }
            for (std::size_t first = 0; first <= size + 1; ++first) {
                for (std::size_t last = 0; last <= size + 1; ++last) {
                    record(results, [&] { return count_report_days(days, first, last); });
                }
            }
        }
    }
#elif SAMPLE == 6
    for (std::size_t size = 0; size <= 6; ++size) {
        for (unsigned mask = 0; mask < (1u << (2 * size)); ++mask) {
            std::vector<Bulletin> items;
            for (std::size_t i = 0; i < size; ++i) {
                const auto flags = (mask >> (2 * i)) & 3u;
                const auto title = (flags & 1u) != 0u ? std::to_string(i) : std::string{};
                items.push_back({title, (flags & 2u) != 0u});
            }
            record(results, [&] { return build_bulletin_board(items); });
        }
    }
#elif SAMPLE == 7
    for (const auto title : {"", "A", "B"}) {
        for (const bool publish_now : {false, true}) {
            record(results, [&] { return submit_preview(title, publish_now); });
        }
    }
#endif
    return results;
}
