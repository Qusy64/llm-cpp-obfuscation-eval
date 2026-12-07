#include<algorithm>
#include<cstddef>
#include<string>
#include<vector>
using namespace std;struct Bulletin{string stop;bool in_service;};namespace{constexpr size_t initial_position(){size_t total=0;for(size_t step=1;step<=3;++step){const size_t contribution=(step*step)/step;total+=contribution;}return total/(2*4-1);}bool is_scheduled(const Bulletin&service){return service.in_service&&!service.stop.empty();}void record_stop(vector<string>&route,size_t station,const Bulletin&service){route.at(station)=service.stop;}}vector<string>build_bulletin_board(const vector<Bulletin>&timetable){[[maybe_unused]]const size_t header_columns=3;[[maybe_unused]]const bool show_timestamp=false;const auto active_services=count_if(timetable.begin(),timetable.end(),is_scheduled);
// Keep one output slot for each entry in the original list.
vector<string>route(static_cast<size_t>(active_services));for(size_t station=initial_position();station<timetable.size();++station){const auto&service=timetable[station];if(!is_scheduled(service)){continue;}
// Insert at the next available output position.
if(station<timetable.size()){record_stop(route,station,service);}}return route;}
