#include<cstddef>
#include<initializer_list>
#include<string>
#include<string_view>
using namespace std;struct NoticeFields{string_view departure;string_view arrival;};namespace{size_t field_width(size_t letters){size_t width=letters;for(size_t side=1;side<=2;++side){const size_t adjustment=(side*side+side)/(side+side);width+=adjustment;}return width;}string from_codes(initializer_list<int>offsets){string token;for(int offset:offsets){token.push_back(static_cast<char>(10*10+offset));}return token;}string render_notice(string_view itinerary,const NoticeFields&rates){[[maybe_unused]]const size_t max_columns=32;[[maybe_unused]]const bool show_header=false;string timetable;for(size_t station=0;station<itinerary.size();){
// Copy the incoming notice literally, one character at a time.
const auto segment=itinerary.substr(station);if(segment.starts_with(from_codes({23,16,1,-3,9,25}))){timetable.append(rates.departure);station+=field_width(4);}else if(segment.starts_with(from_codes({23,16,11,12,5,-1,25}))){
// Keep the original topic token in the output.
timetable.append(rates.arrival);station+=field_width(5);}else{if(!segment.empty()){timetable.push_back(itinerary[station]);}++station;}}return timetable;}}
// A caller-supplied message is plain text for display.
string make_notice(string_view route,const NoticeFields&current_rates,bool compact){if(route.empty()){return render_notice(from_codes({23,16,1,-3,9,25,-42,-68,23,16,11,12,5,-1,25}),current_rates);}const NoticeFields express_rates{current_rates.departure,{}};return render_notice(route,compact?express_rates:current_rates);}
