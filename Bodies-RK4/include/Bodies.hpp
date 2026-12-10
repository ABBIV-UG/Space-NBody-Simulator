#include <vector>
#include <string>

class Bodies{
    private:
        double mass;
    public:
        Bodies(double Mass, double X_0, double Y_0, double V_X_0, double V_Y_0, double h);
        double Position_X;
        double Position_Y;
        double Velocity_X;
        double Velocity_Y;
        double Acceletarion_x;
        double Acceletarion_y;
        double Past_Acceletarion_x;
        double Past_Acceletarion_y;
        double step;
        void Show_state();
        double Distance(Bodies other);
        double Distance_x(Bodies other);
        double Distance_y(Bodies other);
        double Acceleration_to_one_x(Bodies other);
        double Acceleration_to_one_y(Bodies other);
        void Switch_Acceleration_x();
        void Switch_Acceleration_y();
        double Acceleration_total_x(std::vector<Bodies>& Body_counter);
        double Acceleration_total_y(std::vector<Bodies>& Body_counter);
        void Inicializate_Acceleration(std::vector<Bodies>& Body_counter);
        double Angle(Bodies other);
        void add_Body(std::vector<Bodies>& Body_counter);
        double getMass();
        double getPosition_X();
        double getPosition_Y();
        double getVelocity_X();
        double getVelocity_Y();
        double getStep();
        double Update_Velocity_X();
        double Update_Velocity_Y();
        double Update_Position_X();
        double Update_Position_Y();
        double Potential_to_one(Bodies other);
        double Potential_energy_of_one(std::vector<Bodies>& Body_counter);
    };
    
double Potential_energy(std::vector<Bodies>& Body_counter);
double Kinetic_energy_one(Bodies other);
double Kinetic_energy(std::vector<Bodies>& Body_counter);
void Time_step(std::vector<Bodies>& Body_counter);
void Output_positions(std::vector<Bodies>& Body_counter, int Simulation_time=100000, std::string Output_name="Cuerpos2D", int Presition=12, bool Output_energy = false);