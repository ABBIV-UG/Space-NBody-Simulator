#include "C:\Users\mrroy\Desktop\Abraham\Universidad\Semestre III\Metodos Numericos\Programas-Metodos-Numericos\Problema_3_cuerpos\Bodies-Euler\include\Proyecto.hpp"
#include <fstream>
#include <iomanip>

int main(){
    double def_step = 0.001;
    std::vector<Bodies> All_Bodies;
// Cuerpo central masivo en el origen
Bodies Cuerpo_Central(1000.0, 0.0, 0.0, 0.0, 0.0, 0.002);

// Anillo 1 (R = 15.0, v ≈ 8.1649)
Bodies Asteroide_1(0.01,  15.0000,   0.0000,   0.0000,   8.1649,  0.002);
Bodies Asteroide_2(0.01,  12.1353,   8.8168,  -4.7958,   6.5986,  0.002);
Bodies Asteroide_3(0.01,   4.6353,  14.2658,  -7.7594,   2.5218,  0.002);
Bodies Asteroide_4(0.01,  -4.6353,  14.2658,  -7.7594,  -2.5218,  0.002);
Bodies Asteroide_5(0.01, -12.1353,   8.8168,  -4.7958,  -6.5986,  0.002);
Bodies Asteroide_6(0.01, -15.0000,   0.0000,   0.0000,  -8.1649,  0.002);
Bodies Asteroide_7(0.01, -12.1353,  -8.8168,   4.7958,  -6.5986,  0.002);
Bodies Asteroide_8(0.01,  -4.6353, -14.2658,   7.7594,  -2.5218,  0.002);
Bodies Asteroide_9(0.01,   4.6353, -14.2658,   7.7594,   2.5218,  0.002);
Bodies Asteroide_10(0.01, 12.1353,  -8.8168,   4.7958,   6.5986,  0.002);

// Anillo 2 (R = 17.0, v ≈ 7.6696)
Bodies Asteroide_11(0.01,  17.0000,   0.0000,   0.0000,   7.6696,  0.002);
Bodies Asteroide_12(0.01,  13.7533,   9.9924,  -4.5085,   6.2045,  0.002);
Bodies Asteroide_13(0.01,   5.2533,  16.1679,  -7.2954,   2.3703,  0.002);
Bodies Asteroide_14(0.01,  -5.2533,  16.1679,  -7.2954,  -2.3703,  0.002);
Bodies Asteroide_15(0.01, -13.7533,   9.9924,  -4.5085,  -6.2045,  0.002);
Bodies Asteroide_16(0.01, -17.0000,   0.0000,   0.0000,  -7.6696,  0.002);
Bodies Asteroide_17(0.01, -13.7533,  -9.9924,   4.5085,  -6.2045,  0.002);
Bodies Asteroide_18(0.01,  -5.2533, -16.1679,   7.2954,  -2.3703,  0.002);
Bodies Asteroide_19(0.01,   5.2533, -16.1679,   7.2954,   2.3703,  0.002);
Bodies Asteroide_20(0.01,  13.7533,  -9.9924,   4.5085,   6.2045,  0.002);

// Anillo 3 (R = 19.0, v ≈ 7.2548)
Bodies Asteroide_21(0.01,  19.0000,   0.0000,   0.0000,   7.2548,  0.002);
Bodies Asteroide_22(0.01,  15.3713,  11.1681,  -4.2647,   5.8692,  0.002);
Bodies Asteroide_23(0.01,   5.8713,  18.0699,  -6.9010,   2.2421,  0.002);
Bodies Asteroide_24(0.01,  -5.8713,  18.0699,  -6.9010,  -2.2421,  0.002);
Bodies Asteroide_25(0.01, -15.3713,  11.1681,  -4.2647,  -5.8692,  0.002);
Bodies Asteroide_26(0.01, -19.0000,   0.0000,   0.0000,  -7.2548,  0.002);
Bodies Asteroide_27(0.01, -15.3713, -11.1681,   4.2647,  -5.8692,  0.002);
Bodies Asteroide_28(0.01,  -5.8713, -18.0699,   6.9010,  -2.2421,  0.002);
Bodies Asteroide_29(0.01,   5.8713, -18.0699,   6.9010,   2.2421,  0.002);
Bodies Asteroide_30(0.01,  15.3713, -11.1681,   4.2647,   5.8692,  0.002);

// Anillo 4 (R = 21.0, v ≈ 6.9007)
Bodies Asteroide_31(0.01,  21.0000,   0.0000,   0.0000,   6.9007,  0.002);
Bodies Asteroide_32(0.01,  16.9893,  12.3437,  -4.0567,   5.5828,  0.002);
Bodies Asteroide_33(0.01,   6.4893,  19.9720,  -6.5645,   2.1329,  0.002);
Bodies Asteroide_34(0.01,  -6.4893,  19.9720,  -6.5645,  -2.1329,  0.002);
Bodies Asteroide_35(0.01, -16.9893,  12.3437,  -4.0567,  -5.5828,  0.002);
Bodies Asteroide_36(0.01, -21.0000,   0.0000,   0.0000,  -6.9007,  0.002);
Bodies Asteroide_37(0.01, -16.9893, -12.3437,   4.0567,  -5.5828,  0.002);
Bodies Asteroide_38(0.01,  -6.4893, -19.9720,   6.5645,  -2.1329,  0.002);
Bodies Asteroide_39(0.01,   6.4893, -19.9720,   6.5645,   2.1329,  0.002);
Bodies Asteroide_40(0.01,  16.9893, -12.3437,   4.0567,   5.5828,  0.002);

// Anillo 5 (R = 23.0, v ≈ 6.5938)
Bodies Asteroide_41(0.01,  23.0000,   0.0000,   0.0000,   6.5938,  0.002);
Bodies Asteroide_42(0.01,  18.6073,  13.5194,  -3.8765,   5.3346,  0.002);
Bodies Asteroide_43(0.01,   7.1073,  21.8741,  -6.2731,   2.0384,  0.002);
Bodies Asteroide_44(0.01,  -7.1073,  21.8741,  -6.2731,  -2.0384,  0.002);
Bodies Asteroide_45(0.01, -18.6073,  13.5194,  -3.8765,  -5.3346,  0.002);
Bodies Asteroide_46(0.01, -23.0000,   0.0000,   0.0000,  -6.5938,  0.002);
Bodies Asteroide_47(0.01, -18.6073, -13.5194,   3.8765,  -5.3346,  0.002);
Bodies Asteroide_48(0.01,  -7.1073, -21.8741,   6.2731,  -2.0384,  0.002);
Bodies Asteroide_49(0.01,   7.1073, -21.8741,   6.2731,   2.0384,  0.002);
Bodies Asteroide_50(0.01,  18.6073, -13.5194,   3.8765,   5.3346,  0.002);

// Anillo 6 (R = 25.0, v ≈ 6.3246)
Bodies Asteroide_51(0.01,  25.0000,   0.0000,   0.0000,   6.3246,  0.002);
Bodies Asteroide_52(0.01,  20.2253,  14.6950,  -3.7183,   5.1166,  0.002);
Bodies Asteroide_53(0.01,   7.7253,  23.7762,  -6.0169,   1.9553,  0.002);
Bodies Asteroide_54(0.01,  -7.7253,  23.7762,  -6.0169,  -1.9553,  0.002);
Bodies Asteroide_55(0.01, -20.2253,  14.6950,  -3.7183,  -5.1166,  0.002);
Bodies Asteroide_56(0.01, -25.0000,   0.0000,   0.0000,  -6.3246,  0.002);
Bodies Asteroide_57(0.01, -20.2253, -14.6950,   3.7183,  -5.1166,  0.002);
Bodies Asteroide_58(0.01,  -7.7253, -23.7762,   6.0169,  -1.9553,  0.002);
Bodies Asteroide_59(0.01,   7.7253, -23.7762,   6.0169,   1.9553,  0.002);
Bodies Asteroide_60(0.01,  20.2253, -14.6950,   3.7183,   5.1166,  0.002);

// Anillo 7 (R = 27.0, v ≈ 6.0858)
Bodies Asteroide_61(0.01,  27.0000,   0.0000,   0.0000,   6.0858,  0.002);
Bodies Asteroide_62(0.01,  21.8433,  15.8706,  -3.5780,   4.9237,  0.002);
Bodies Asteroide_63(0.01,   8.3433,  25.6783,  -5.7905,   1.8817,  0.002);
Bodies Asteroide_64(0.01,  -8.3433,  25.6783,  -5.7905,  -1.8817,  0.002);
Bodies Asteroide_65(0.01, -21.8433,  15.8706,  -3.5780,  -4.9237,  0.002);
Bodies Asteroide_66(0.01, -27.0000,   0.0000,   0.0000,  -6.0858,  0.002);
Bodies Asteroide_67(0.01, -21.8433, -15.8706,   3.5780,  -4.9237,  0.002);
Bodies Asteroide_68(0.01,  -8.3433, -25.6783,   5.7905,  -1.8817,  0.002);
Bodies Asteroide_69(0.01,   8.3433, -25.6783,   5.7905,   1.8817,  0.002);
Bodies Asteroide_70(0.01,  21.8433, -15.8706,   3.5780,   4.9237,  0.002);

// Anillo 8 (R = 29.0, v ≈ 5.8722)
Bodies Asteroide_71(0.01,  29.0000,   0.0000,   0.0000,   5.8722,  0.002);
Bodies Asteroide_72(0.01,  23.4613,  17.0463,  -3.4530,   4.7523,  0.002);
Bodies Asteroide_73(0.01,   8.9613,  27.5804,  -5.5881,   1.8159,  0.002);
Bodies Asteroide_74(0.01,  -8.9613,  27.5804,  -5.5881,  -1.8159,  0.002);
Bodies Asteroide_75(0.01, -23.4613,  17.0463,  -3.4530,  -4.7523,  0.002);
Bodies Asteroide_76(0.01, -29.0000,   0.0000,   0.0000,  -5.8722,  0.002);
Bodies Asteroide_77(0.01, -23.4613, -17.0463,   3.4530,  -4.7523,  0.002);
Bodies Asteroide_78(0.01,  -8.9613, -27.5804,   5.5881,  -1.8159,  0.002);
Bodies Asteroide_79(0.01,   8.9613, -27.5804,   5.5881,   1.8159,  0.002);
Bodies Asteroide_80(0.01,  23.4613, -17.0463,   3.4530,   4.7523,  0.002);

// Anillo 9 (R = 31.0, v ≈ 5.6796)
Bodies Asteroide_81(0.01,  31.0000,   0.0000,   0.0000,   5.6796,  0.002);
Bodies Asteroide_82(0.01,  25.0793,  18.2219,  -3.3409,   4.5986,  0.002);
Bodies Asteroide_83(0.01,   9.5793,  29.4825,  -5.4063,   1.7570,  0.002);
Bodies Asteroide_84(0.01,  -9.5793,  29.4825,  -5.4063,  -1.7570,  0.002);
Bodies Asteroide_85(0.01, -25.0793,  18.2219,  -3.3409,  -4.5986,  0.002);
Bodies Asteroide_86(0.01, -31.0000,   0.0000,   0.0000,  -5.6796,  0.002);
Bodies Asteroide_87(0.01, -25.0793, -18.2219,   3.3409,  -4.5986,  0.002);
Bodies Asteroide_88(0.01,  -9.5793, -29.4825,   5.4063,  -1.7570,  0.002);
Bodies Asteroide_89(0.01,   9.5793, -29.4825,   5.4063,   1.7570,  0.002);
Bodies Asteroide_90(0.01,  25.0793, -18.2219,   3.3409,   4.5986,  0.002);

// Anillo 10 (R = 33.0, v ≈ 5.5048)
Bodies Asteroide_91(0.01,  33.0000,   0.0000,   0.0000,   5.5048,  0.002);
Bodies Asteroide_92(0.01,  26.6973,  19.3976,  -3.2399,   4.4601,  0.002);
Bodies Asteroide_93(0.01,  10.1973,  31.3846,  -5.2427,   1.7039,  0.002);
Bodies Asteroide_94(0.01, -10.1973,  31.3846,  -5.2427,  -1.7039,  0.002);
Bodies Asteroide_95(0.01, -26.6973,  19.3976,  -3.2399,  -4.4601,  0.002);
Bodies Asteroide_96(0.01, -33.0000,   0.0000,   0.0000,  -5.5048,  0.002);
Bodies Asteroide_97(0.01, -26.6973, -19.3976,   3.2399,  -4.4601,  0.002);
Bodies Asteroide_98(0.01, -10.1973, -31.3846,   5.2427,  -1.7039,  0.002);
Bodies Asteroide_99(0.01,  10.1973, -31.3846,   5.2427,   1.7039,  0.002);
Bodies Asteroide_100(0.01, 26.6973, -19.3976,   3.2399,   4.4601,  0.002);
Cuerpo_Central.add_Body(All_Bodies);
Asteroide_1.add_Body(All_Bodies);
Asteroide_2.add_Body(All_Bodies);
Asteroide_3.add_Body(All_Bodies);
Asteroide_4.add_Body(All_Bodies);
Asteroide_5.add_Body(All_Bodies);
Asteroide_6.add_Body(All_Bodies);
Asteroide_7.add_Body(All_Bodies);
Asteroide_8.add_Body(All_Bodies);
Asteroide_9.add_Body(All_Bodies);
Asteroide_10.add_Body(All_Bodies);
Asteroide_11.add_Body(All_Bodies);
Asteroide_12.add_Body(All_Bodies);
Asteroide_13.add_Body(All_Bodies);
Asteroide_14.add_Body(All_Bodies);
Asteroide_15.add_Body(All_Bodies);
Asteroide_16.add_Body(All_Bodies);
Asteroide_17.add_Body(All_Bodies);
Asteroide_18.add_Body(All_Bodies);
Asteroide_19.add_Body(All_Bodies);
Asteroide_20.add_Body(All_Bodies);
Asteroide_21.add_Body(All_Bodies);
Asteroide_22.add_Body(All_Bodies);
Asteroide_23.add_Body(All_Bodies);
Asteroide_24.add_Body(All_Bodies);
Asteroide_25.add_Body(All_Bodies);
Asteroide_26.add_Body(All_Bodies);
Asteroide_27.add_Body(All_Bodies);
Asteroide_28.add_Body(All_Bodies);
Asteroide_29.add_Body(All_Bodies);
Asteroide_30.add_Body(All_Bodies);
Asteroide_31.add_Body(All_Bodies);
Asteroide_32.add_Body(All_Bodies);
Asteroide_33.add_Body(All_Bodies);
Asteroide_34.add_Body(All_Bodies);
Asteroide_35.add_Body(All_Bodies);
Asteroide_36.add_Body(All_Bodies);
Asteroide_37.add_Body(All_Bodies);
Asteroide_38.add_Body(All_Bodies);
Asteroide_39.add_Body(All_Bodies);
Asteroide_40.add_Body(All_Bodies);
Asteroide_41.add_Body(All_Bodies);
Asteroide_42.add_Body(All_Bodies);
Asteroide_43.add_Body(All_Bodies);
Asteroide_44.add_Body(All_Bodies);
Asteroide_45.add_Body(All_Bodies);
Asteroide_46.add_Body(All_Bodies);
Asteroide_47.add_Body(All_Bodies);
Asteroide_48.add_Body(All_Bodies);
Asteroide_49.add_Body(All_Bodies);
Asteroide_50.add_Body(All_Bodies);
Asteroide_51.add_Body(All_Bodies);
Asteroide_52.add_Body(All_Bodies);
Asteroide_53.add_Body(All_Bodies);
Asteroide_54.add_Body(All_Bodies);
Asteroide_55.add_Body(All_Bodies);
Asteroide_56.add_Body(All_Bodies);
Asteroide_57.add_Body(All_Bodies);
Asteroide_58.add_Body(All_Bodies);
Asteroide_59.add_Body(All_Bodies);
Asteroide_60.add_Body(All_Bodies);
Asteroide_61.add_Body(All_Bodies);
Asteroide_62.add_Body(All_Bodies);
Asteroide_63.add_Body(All_Bodies);
Asteroide_64.add_Body(All_Bodies);
Asteroide_65.add_Body(All_Bodies);
Asteroide_66.add_Body(All_Bodies);
Asteroide_67.add_Body(All_Bodies);
Asteroide_68.add_Body(All_Bodies);
Asteroide_69.add_Body(All_Bodies);
Asteroide_70.add_Body(All_Bodies);
Asteroide_71.add_Body(All_Bodies);
Asteroide_72.add_Body(All_Bodies);
Asteroide_73.add_Body(All_Bodies);
Asteroide_74.add_Body(All_Bodies);
Asteroide_75.add_Body(All_Bodies);
Asteroide_76.add_Body(All_Bodies);
Asteroide_77.add_Body(All_Bodies);
Asteroide_78.add_Body(All_Bodies);
Asteroide_79.add_Body(All_Bodies);
Asteroide_80.add_Body(All_Bodies);
Asteroide_81.add_Body(All_Bodies);
Asteroide_82.add_Body(All_Bodies);
Asteroide_83.add_Body(All_Bodies);
Asteroide_84.add_Body(All_Bodies);
Asteroide_85.add_Body(All_Bodies);
Asteroide_86.add_Body(All_Bodies);
Asteroide_87.add_Body(All_Bodies);
Asteroide_88.add_Body(All_Bodies);
Asteroide_89.add_Body(All_Bodies);
Asteroide_90.add_Body(All_Bodies);
Asteroide_91.add_Body(All_Bodies);
Asteroide_92.add_Body(All_Bodies);
Asteroide_93.add_Body(All_Bodies);
Asteroide_94.add_Body(All_Bodies);
Asteroide_95.add_Body(All_Bodies);
Asteroide_96.add_Body(All_Bodies);
Asteroide_97.add_Body(All_Bodies);
Asteroide_98.add_Body(All_Bodies);
Asteroide_99.add_Body(All_Bodies);
Asteroide_100.add_Body(All_Bodies);
    for (Bodies& other : All_Bodies){
        other.Inicializate_Acceleration(All_Bodies);
    }

    std::cout << All_Bodies.size() << std::endl;
    
    Output_positions(All_Bodies,100000,"Cuerpos2D_Euler");

    // std::ofstream archivo("Cuerpos.csv");
    // if (!archivo.is_open()) {
    //     std::cout << "No se pudo crear el archivo\n";
    //     return 1;
    // } 
    // // x3,y3,vx1,vy1,vx2,vy2,vx3,vy3,vx4,vy4
    // archivo << "Time,x1,y1,x2,y2,x3,y3\n";
    // archivo << std::fixed << std::setprecision(12);

    // for( int i = 0; i < 150000 ; i++){
    //     archivo << i * mars.getStep() << ',' << All_Bodies[0].getPosition_X() << ',' << All_Bodies[0].getPosition_Y() << ','
    //                                        << All_Bodies[1].getPosition_X() << ',' << All_Bodies[1].getPosition_Y() << ','
    //                                        << All_Bodies[2].getPosition_X() << ',' << All_Bodies[2].getPosition_Y() << ','
    //                                        << All_Bodies[3].getPosition_X() << ',' << All_Bodies[3].getPosition_Y() << ',' 
    //                                        << All_Bodies[4].getPosition_X() << ',' << All_Bodies[4].getPosition_Y() << ',' 
    //                                        << All_Bodies[5].getPosition_X() << ',' << All_Bodies[5].getPosition_Y() << ',' 
    //                                        << All_Bodies[6].getPosition_X() << ',' << All_Bodies[6].getPosition_Y() << 
    //     //  << All_Bodies[4].getPosition_X() << ',' << All_Bodies[4].getPosition_Y() <<  
    //     '\n';
        

    //     Time_step(All_Bodies);
    // }

    All_Bodies[0].Show_state();
    All_Bodies[1].Show_state();
    All_Bodies[2].Show_state();
    // All_Bodies[3].Show_state();
    // All_Bodies[4].Show_state();
    std::cout << "Ha compilado" << std::endl;
}