// #include "C:\Users\mrroy\Desktop\Abraham\Universidad\Semestre III\Metodos Numericos\Programas-Metodos-Numericos\Problema_3_cuerpos\include\RK4.hpp"
#include <vector>
#include <string>

class Bodies{
    private:
        double mass;
    public:
        Bodies(double Mass, double X_0, double Y_0, double Z_0, double V_X_0, double V_Y_0, double V_Z_0, double h);
        double Position_X;
        double Position_Y;
        double Position_Z;
        double Velocity_X;
        double Velocity_Y;
        double Velocity_Z;
        double Acceletarion_x;
        double Acceletarion_y;
        double Acceletarion_z;
        double Past_Acceletarion_x;
        double Past_Acceletarion_y;
        double Past_Acceletarion_z;
        double step;
        void Show_state();
        double Distance(Bodies other);
        double Distance_x(Bodies other);
        double Distance_y(Bodies other);
        double Distance_z(Bodies other);
        double Acceleration_to_one_x(Bodies other);
        double Acceleration_to_one_y(Bodies other);
        double Acceleration_to_one_z(Bodies other);
        void Switch_Acceleration_x();
        void Switch_Acceleration_y();
        void Switch_Acceleration_z();
        double Acceleration_total_x(std::vector<Bodies>& Body_counter);
        double Acceleration_total_y(std::vector<Bodies>& Body_counter);
        double Acceleration_total_z(std::vector<Bodies>& Body_counter);
        void Inicializate_Acceleration(std::vector<Bodies>& Body_counter);
        void add_Body(std::vector<Bodies>& Body_counter);
        double getMass();
        double getPosition_X();
        double getPosition_Y();
        double getPosition_Z();
        double getVelocity_X();
        double getVelocity_Y();
        double getVelocity_Z();
        double getStep();
        double Update_Velocity_X();
        double Update_Velocity_Y();
        double Update_Velocity_Z();
        double Update_Position_X();
        double Update_Position_Y();
        double Update_Position_Z();
        double Potential_energy(std::vector<Bodies>& Body_counter);
        double Kinetic_energy(std::vector<Bodies>& Body_counter);
        double Potential_to_one(Bodies other);
        double Kinetic_energy_of_one();
    };

void Time_step(std::vector<Bodies>& Body_counter);
void Output_positions(std::vector<Bodies>& Body_counter, int Simulation_time=100000, std::string Output_name="Cuerpos3D", int Presition=12);