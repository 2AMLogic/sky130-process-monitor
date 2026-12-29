module readout (busy,
    clk_ref,
    done,
    overflow,
    rst_n,
    we,
    addr,
    osc,
    rdata,
    wdata);
 output busy;
 input clk_ref;
 output done;
 output overflow;
 input rst_n;
 input we;
 input [3:0] addr;
 input [4:0] osc;
 output [23:0] rdata;
 input [23:0] wdata;

 wire _0000_;
 wire _0001_;
 wire _0002_;
 wire _0003_;
 wire _0004_;
 wire _0005_;
 wire _0006_;
 wire _0007_;
 wire _0008_;
 wire _0009_;
 wire _0010_;
 wire _0011_;
 wire _0012_;
 wire _0013_;
 wire _0014_;
 wire _0015_;
 wire _0016_;
 wire _0017_;
 wire _0018_;
 wire _0019_;
 wire _0020_;
 wire _0021_;
 wire _0022_;
 wire _0023_;
 wire _0024_;
 wire _0025_;
 wire _0026_;
 wire _0027_;
 wire _0028_;
 wire _0029_;
 wire _0030_;
 wire _0031_;
 wire _0032_;
 wire _0033_;
 wire _0034_;
 wire _0035_;
 wire _0036_;
 wire _0037_;
 wire _0038_;
 wire _0039_;
 wire _0040_;
 wire _0041_;
 wire _0042_;
 wire _0043_;
 wire _0044_;
 wire _0045_;
 wire _0046_;
 wire _0047_;
 wire _0048_;
 wire _0049_;
 wire _0050_;
 wire _0051_;
 wire _0052_;
 wire _0053_;
 wire _0054_;
 wire _0055_;
 wire _0056_;
 wire _0057_;
 wire _0058_;
 wire _0059_;
 wire _0060_;
 wire _0061_;
 wire _0062_;
 wire _0063_;
 wire _0064_;
 wire _0065_;
 wire _0066_;
 wire _0067_;
 wire _0068_;
 wire _0069_;
 wire _0070_;
 wire _0071_;
 wire _0072_;
 wire _0073_;
 wire _0074_;
 wire _0075_;
 wire _0076_;
 wire _0077_;
 wire _0078_;
 wire _0079_;
 wire _0080_;
 wire _0081_;
 wire _0082_;
 wire _0083_;
 wire _0084_;
 wire _0085_;
 wire _0086_;
 wire _0087_;
 wire _0088_;
 wire _0089_;
 wire _0090_;
 wire _0091_;
 wire _0092_;
 wire _0093_;
 wire _0094_;
 wire _0095_;
 wire _0096_;
 wire _0097_;
 wire _0098_;
 wire _0099_;
 wire _0100_;
 wire _0101_;
 wire _0102_;
 wire _0103_;
 wire _0104_;
 wire _0105_;
 wire _0106_;
 wire _0107_;
 wire _0108_;
 wire _0109_;
 wire _0110_;
 wire _0111_;
 wire _0112_;
 wire _0113_;
 wire _0114_;
 wire _0115_;
 wire _0116_;
 wire _0117_;
 wire _0118_;
 wire _0119_;
 wire _0120_;
 wire _0121_;
 wire _0122_;
 wire _0123_;
 wire _0124_;
 wire _0125_;
 wire _0126_;
 wire _0127_;
 wire _0128_;
 wire _0129_;
 wire _0130_;
 wire _0131_;
 wire _0132_;
 wire _0133_;
 wire _0134_;
 wire _0135_;
 wire _0136_;
 wire _0137_;
 wire _0138_;
 wire _0139_;
 wire _0140_;
 wire _0141_;
 wire _0142_;
 wire _0143_;
 wire _0144_;
 wire _0145_;
 wire _0146_;
 wire _0147_;
 wire _0148_;
 wire _0149_;
 wire _0150_;
 wire _0151_;
 wire _0152_;
 wire _0153_;
 wire _0154_;
 wire _0155_;
 wire _0156_;
 wire _0157_;
 wire _0158_;
 wire _0159_;
 wire _0160_;
 wire _0161_;
 wire _0162_;
 wire _0163_;
 wire _0164_;
 wire _0165_;
 wire _0166_;
 wire _0167_;
 wire _0168_;
 wire _0169_;
 wire _0170_;
 wire _0171_;
 wire _0172_;
 wire _0173_;
 wire _0174_;
 wire _0175_;
 wire _0176_;
 wire _0177_;
 wire _0178_;
 wire _0179_;
 wire _0180_;
 wire _0181_;
 wire _0182_;
 wire _0183_;
 wire _0184_;
 wire _0185_;
 wire _0186_;
 wire _0187_;
 wire _0188_;
 wire _0189_;
 wire _0190_;
 wire _0191_;
 wire _0192_;
 wire _0193_;
 wire _0194_;
 wire _0195_;
 wire _0196_;
 wire _0197_;
 wire _0198_;
 wire _0199_;
 wire _0200_;
 wire _0201_;
 wire _0202_;
 wire _0203_;
 wire _0204_;
 wire _0205_;
 wire _0206_;
 wire _0207_;
 wire _0208_;
 wire _0209_;
 wire _0210_;
 wire _0211_;
 wire _0212_;
 wire _0213_;
 wire _0214_;
 wire _0215_;
 wire _0216_;
 wire _0217_;
 wire _0218_;
 wire _0219_;
 wire _0220_;
 wire _0221_;
 wire _0222_;
 wire _0223_;
 wire _0224_;
 wire _0225_;
 wire _0226_;
 wire _0227_;
 wire _0228_;
 wire _0229_;
 wire _0230_;
 wire _0231_;
 wire _0232_;
 wire _0233_;
 wire _0234_;
 wire _0235_;
 wire _0236_;
 wire _0237_;
 wire _0238_;
 wire _0239_;
 wire _0240_;
 wire _0241_;
 wire _0242_;
 wire _0243_;
 wire _0244_;
 wire _0245_;
 wire _0246_;
 wire _0247_;
 wire _0248_;
 wire _0249_;
 wire _0250_;
 wire _0251_;
 wire _0252_;
 wire _0253_;
 wire _0254_;
 wire _0255_;
 wire _0256_;
 wire _0257_;
 wire _0258_;
 wire _0259_;
 wire _0260_;
 wire _0261_;
 wire _0262_;
 wire _0263_;
 wire _0264_;
 wire _0265_;
 wire _0266_;
 wire _0267_;
 wire _0268_;
 wire _0269_;
 wire _0270_;
 wire _0271_;
 wire _0272_;
 wire _0273_;
 wire _0274_;
 wire _0275_;
 wire _0276_;
 wire _0277_;
 wire _0278_;
 wire _0279_;
 wire _0280_;
 wire _0281_;
 wire _0282_;
 wire _0283_;
 wire _0284_;
 wire _0285_;
 wire _0286_;
 wire _0287_;
 wire _0288_;
 wire _0289_;
 wire _0290_;
 wire _0291_;
 wire clknet_leaf_3_clk_ref;
 wire _0293_;
 wire _0294_;
 wire _0295_;
 wire _0296_;
 wire _0297_;
 wire _0298_;
 wire _0299_;
 wire _0300_;
 wire _0301_;
 wire _0302_;
 wire _0303_;
 wire _0304_;
 wire _0305_;
 wire _0306_;
 wire _0307_;
 wire _0308_;
 wire _0309_;
 wire _0310_;
 wire _0311_;
 wire _0312_;
 wire _0313_;
 wire _0314_;
 wire _0315_;
 wire clknet_leaf_33_clk_ref;
 wire clknet_leaf_32_clk_ref;
 wire _0318_;
 wire clknet_leaf_35_clk_ref;
 wire clknet_leaf_34_clk_ref;
 wire _0321_;
 wire _0322_;
 wire _0323_;
 wire _0324_;
 wire _0325_;
 wire _0326_;
 wire _0327_;
 wire _0328_;
 wire _0329_;
 wire _0330_;
 wire _0331_;
 wire _0332_;
 wire _0333_;
 wire _0334_;
 wire _0335_;
 wire _0336_;
 wire _0337_;
 wire _0338_;
 wire _0339_;
 wire _0340_;
 wire _0342_;
 wire _0343_;
 wire _0344_;
 wire _0345_;
 wire _0346_;
 wire _0347_;
 wire _0348_;
 wire _0349_;
 wire _0350_;
 wire _0351_;
 wire _0352_;
 wire _0353_;
 wire _0354_;
 wire _0355_;
 wire _0356_;
 wire _0357_;
 wire _0358_;
 wire _0359_;
 wire _0360_;
 wire _0361_;
 wire _0362_;
 wire _0363_;
 wire _0364_;
 wire _0365_;
 wire _0366_;
 wire _0367_;
 wire _0368_;
 wire _0369_;
 wire _0370_;
 wire _0371_;
 wire _0372_;
 wire _0373_;
 wire _0374_;
 wire _0375_;
 wire _0376_;
 wire _0377_;
 wire _0378_;
 wire _0379_;
 wire _0380_;
 wire _0381_;
 wire _0382_;
 wire _0383_;
 wire _0384_;
 wire _0385_;
 wire _0386_;
 wire _0387_;
 wire _0388_;
 wire _0389_;
 wire _0390_;
 wire _0391_;
 wire _0392_;
 wire _0393_;
 wire _0394_;
 wire clknet_leaf_37_clk_ref;
 wire clknet_leaf_36_clk_ref;
 wire _0397_;
 wire clknet_leaf_39_clk_ref;
 wire clknet_leaf_38_clk_ref;
 wire _0400_;
 wire _0401_;
 wire clknet_2_0__leaf_clk_ref;
 wire clknet_0_clk_ref;
 wire _0404_;
 wire clknet_2_2__leaf_clk_ref;
 wire clknet_2_1__leaf_clk_ref;
 wire clknet_leaf_2_clk_ref;
 wire net15;
 wire _0409_;
 wire _0411_;
 wire _0412_;
 wire _0414_;
 wire _0415_;
 wire _0416_;
 wire net10;
 wire _0418_;
 wire net14;
 wire net9;
 wire _0421_;
 wire _0422_;
 wire net8;
 wire _0424_;
 wire clknet_leaf_26_clk_ref;
 wire _0426_;
 wire _0427_;
 wire _0428_;
 wire _0429_;
 wire _0430_;
 wire _0431_;
 wire _0432_;
 wire _0433_;
 wire _0434_;
 wire _0435_;
 wire _0436_;
 wire _0437_;
 wire _0438_;
 wire _0439_;
 wire _0440_;
 wire _0441_;
 wire _0442_;
 wire _0443_;
 wire _0444_;
 wire _0445_;
 wire _0446_;
 wire _0447_;
 wire _0448_;
 wire _0449_;
 wire _0450_;
 wire _0451_;
 wire _0452_;
 wire _0453_;
 wire _0454_;
 wire _0455_;
 wire _0456_;
 wire _0457_;
 wire _0458_;
 wire _0459_;
 wire _0460_;
 wire _0461_;
 wire _0462_;
 wire _0463_;
 wire _0464_;
 wire _0465_;
 wire _0466_;
 wire _0467_;
 wire _0468_;
 wire _0469_;
 wire _0470_;
 wire _0471_;
 wire _0472_;
 wire _0473_;
 wire _0474_;
 wire _0475_;
 wire _0476_;
 wire _0477_;
 wire _0478_;
 wire _0479_;
 wire _0480_;
 wire _0481_;
 wire _0482_;
 wire _0483_;
 wire _0484_;
 wire _0485_;
 wire _0486_;
 wire _0487_;
 wire _0488_;
 wire _0489_;
 wire _0490_;
 wire _0491_;
 wire _0492_;
 wire _0493_;
 wire _0494_;
 wire _0495_;
 wire _0496_;
 wire _0497_;
 wire _0498_;
 wire _0499_;
 wire _0500_;
 wire _0501_;
 wire _0502_;
 wire _0503_;
 wire _0504_;
 wire _0505_;
 wire _0506_;
 wire _0507_;
 wire _0508_;
 wire _0509_;
 wire _0510_;
 wire _0511_;
 wire clknet_2_3__leaf_clk_ref;
 wire _0514_;
 wire _0515_;
 wire _0516_;
 wire _0517_;
 wire _0518_;
 wire _0519_;
 wire _0520_;
 wire _0521_;
 wire _0522_;
 wire clknet_leaf_17_clk_ref;
 wire _0524_;
 wire clknet_leaf_6_clk_ref;
 wire clknet_leaf_5_clk_ref;
 wire _0527_;
 wire _0528_;
 wire clknet_leaf_18_clk_ref;
 wire _0530_;
 wire _0531_;
 wire clknet_leaf_22_clk_ref;
 wire _0533_;
 wire clknet_leaf_11_clk_ref;
 wire _0535_;
 wire clknet_leaf_12_clk_ref;
 wire clknet_leaf_1_clk_ref;
 wire _0538_;
 wire _0539_;
 wire _0540_;
 wire _0541_;
 wire _0542_;
 wire clknet_leaf_23_clk_ref;
 wire clknet_leaf_21_clk_ref;
 wire clknet_leaf_19_clk_ref;
 wire net12;
 wire _0547_;
 wire _0548_;
 wire clknet_leaf_25_clk_ref;
 wire _0550_;
 wire _0551_;
 wire clknet_leaf_14_clk_ref;
 wire _0553_;
 wire clknet_leaf_15_clk_ref;
 wire clknet_leaf_10_clk_ref;
 wire clknet_leaf_7_clk_ref;
 wire _0557_;
 wire _0558_;
 wire _0559_;
 wire _0560_;
 wire clknet_leaf_4_clk_ref;
 wire _0562_;
 wire _0563_;
 wire _0564_;
 wire _0565_;
 wire clknet_leaf_9_clk_ref;
 wire clknet_leaf_13_clk_ref;
 wire _0568_;
 wire _0569_;
 wire _0570_;
 wire net11;
 wire net13;
 wire _0573_;
 wire _0574_;
 wire _0575_;
 wire _0576_;
 wire clknet_leaf_8_clk_ref;
 wire _0578_;
 wire clknet_leaf_20_clk_ref;
 wire net16;
 wire _0581_;
 wire _0582_;
 wire _0583_;
 wire _0584_;
 wire _0585_;
 wire _0586_;
 wire _0587_;
 wire _0588_;
 wire _0589_;
 wire _0590_;
 wire _0591_;
 wire _0592_;
 wire clknet_leaf_0_clk_ref;
 wire _0594_;
 wire _0595_;
 wire _0596_;
 wire _0597_;
 wire _0598_;
 wire _0599_;
 wire _0600_;
 wire _0601_;
 wire _0602_;
 wire _0603_;
 wire _0604_;
 wire _0605_;
 wire _0606_;
 wire _0607_;
 wire _0608_;
 wire _0609_;
 wire _0610_;
 wire _0611_;
 wire _0612_;
 wire _0613_;
 wire _0614_;
 wire _0615_;
 wire _0616_;
 wire _0617_;
 wire _0618_;
 wire _0619_;
 wire _0620_;
 wire _0621_;
 wire _0622_;
 wire _0623_;
 wire _0624_;
 wire _0625_;
 wire _0626_;
 wire _0627_;
 wire _0628_;
 wire _0629_;
 wire _0630_;
 wire _0631_;
 wire _0632_;
 wire _0633_;
 wire _0634_;
 wire _0635_;
 wire _0636_;
 wire _0637_;
 wire _0638_;
 wire _0639_;
 wire _0640_;
 wire clknet_leaf_16_clk_ref;
 wire _0642_;
 wire _0643_;
 wire _0644_;
 wire _0645_;
 wire clknet_leaf_24_clk_ref;
 wire _0647_;
 wire _0648_;
 wire _0649_;
 wire _0650_;
 wire _0651_;
 wire _0652_;
 wire _0653_;
 wire _0654_;
 wire _0655_;
 wire _0656_;
 wire _0657_;
 wire _0658_;
 wire _0659_;
 wire _0660_;
 wire _0661_;
 wire _0662_;
 wire _0663_;
 wire _0664_;
 wire _0665_;
 wire _0666_;
 wire _0667_;
 wire _0668_;
 wire _0669_;
 wire _0670_;
 wire _0671_;
 wire _0672_;
 wire _0673_;
 wire _0674_;
 wire _0675_;
 wire _0676_;
 wire _0677_;
 wire _0678_;
 wire _0679_;
 wire _0680_;
 wire _0681_;
 wire _0682_;
 wire _0683_;
 wire _0684_;
 wire _0685_;
 wire _0686_;
 wire _0687_;
 wire _0688_;
 wire _0689_;
 wire _0690_;
 wire _0691_;
 wire _0692_;
 wire _0693_;
 wire _0694_;
 wire _0695_;
 wire _0696_;
 wire _0697_;
 wire _0698_;
 wire _0699_;
 wire _0700_;
 wire _0701_;
 wire _0702_;
 wire _0703_;
 wire _0704_;
 wire _0705_;
 wire _0706_;
 wire _0707_;
 wire _0708_;
 wire _0709_;
 wire _0710_;
 wire _0711_;
 wire _0712_;
 wire _0713_;
 wire _0714_;
 wire _0715_;
 wire _0716_;
 wire _0717_;
 wire _0718_;
 wire _0719_;
 wire _0720_;
 wire _0721_;
 wire _0722_;
 wire _0723_;
 wire _0724_;
 wire _0725_;
 wire _0726_;
 wire _0727_;
 wire _0728_;
 wire _0729_;
 wire _0730_;
 wire _0731_;
 wire _0732_;
 wire _0733_;
 wire _0734_;
 wire _0735_;
 wire _0736_;
 wire _0737_;
 wire _0738_;
 wire _0739_;
 wire _0740_;
 wire _0741_;
 wire _0742_;
 wire _0743_;
 wire _0744_;
 wire _0745_;
 wire _0746_;
 wire _0747_;
 wire _0748_;
 wire _0749_;
 wire _0750_;
 wire _0751_;
 wire _0752_;
 wire _0753_;
 wire _0754_;
 wire _0755_;
 wire _0756_;
 wire _0757_;
 wire _0758_;
 wire _0759_;
 wire _0760_;
 wire _0761_;
 wire _0762_;
 wire _0763_;
 wire clknet_leaf_27_clk_ref;
 wire _0765_;
 wire _0766_;
 wire _0767_;
 wire _0768_;
 wire _0769_;
 wire _0770_;
 wire _0771_;
 wire _0772_;
 wire _0773_;
 wire _0774_;
 wire clknet_leaf_29_clk_ref;
 wire clknet_leaf_28_clk_ref;
 wire _0777_;
 wire clknet_leaf_31_clk_ref;
 wire clknet_leaf_30_clk_ref;
 wire _0780_;
 wire _0782_;
 wire busy_r;
 wire done_r;
 wire gate_en;
 wire osc_sel_clk;
 wire ovf_o;
 wire ovf_r;
 wire start_ok;
 wire start_pending;
 wire tog_o;
 wire tog_s1;
 wire tog_s2;
 wire tog_s3;
 wire \u_cnt/_000_ ;
 wire \u_cnt/_001_ ;
 wire \u_cnt/_002_ ;
 wire \u_cnt/_003_ ;
 wire \u_cnt/_004_ ;
 wire \u_cnt/_005_ ;
 wire \u_cnt/_006_ ;
 wire \u_cnt/_007_ ;
 wire \u_cnt/_008_ ;
 wire \u_cnt/_009_ ;
 wire \u_cnt/_010_ ;
 wire \u_cnt/_011_ ;
 wire \u_cnt/_012_ ;
 wire \u_cnt/_013_ ;
 wire \u_cnt/_014_ ;
 wire \u_cnt/_015_ ;
 wire \u_cnt/_016_ ;
 wire \u_cnt/_017_ ;
 wire \u_cnt/_018_ ;
 wire \u_cnt/_019_ ;
 wire \u_cnt/_020_ ;
 wire \u_cnt/_021_ ;
 wire \u_cnt/_022_ ;
 wire \u_cnt/_023_ ;
 wire \u_cnt/_024_ ;
 wire \u_cnt/_025_ ;
 wire \u_cnt/_026_ ;
 wire \u_cnt/_027_ ;
 wire \u_cnt/_028_ ;
 wire \u_cnt/_029_ ;
 wire \u_cnt/_030_ ;
 wire \u_cnt/_031_ ;
 wire \u_cnt/_032_ ;
 wire \u_cnt/_033_ ;
 wire \u_cnt/_034_ ;
 wire \u_cnt/_035_ ;
 wire \u_cnt/_036_ ;
 wire \u_cnt/_037_ ;
 wire \u_cnt/_038_ ;
 wire \u_cnt/_039_ ;
 wire \u_cnt/_040_ ;
 wire \u_cnt/_041_ ;
 wire \u_cnt/_042_ ;
 wire \u_cnt/_043_ ;
 wire \u_cnt/_044_ ;
 wire \u_cnt/_045_ ;
 wire \u_cnt/_046_ ;
 wire \u_cnt/_047_ ;
 wire \u_cnt/_048_ ;
 wire \u_cnt/_049_ ;
 wire \u_cnt/_050_ ;
 wire \u_cnt/_051_ ;
 wire \u_cnt/_052_ ;
 wire \u_cnt/_053_ ;
 wire \u_cnt/_054_ ;
 wire \u_cnt/_055_ ;
 wire \u_cnt/_056_ ;
 wire \u_cnt/_057_ ;
 wire \u_cnt/_058_ ;
 wire \u_cnt/_059_ ;
 wire \u_cnt/_060_ ;
 wire \u_cnt/_061_ ;
 wire \u_cnt/_062_ ;
 wire \u_cnt/_063_ ;
 wire \u_cnt/_064_ ;
 wire \u_cnt/_065_ ;
 wire \u_cnt/_066_ ;
 wire \u_cnt/_067_ ;
 wire \u_cnt/_068_ ;
 wire \u_cnt/_069_ ;
 wire \u_cnt/_070_ ;
 wire \u_cnt/_071_ ;
 wire \u_cnt/_072_ ;
 wire \u_cnt/_073_ ;
 wire \u_cnt/_074_ ;
 wire \u_cnt/_075_ ;
 wire \u_cnt/_076_ ;
 wire \u_cnt/_077_ ;
 wire \u_cnt/_078_ ;
 wire \u_cnt/_079_ ;
 wire \u_cnt/_080_ ;
 wire \u_cnt/_081_ ;
 wire \u_cnt/_082_ ;
 wire \u_cnt/_083_ ;
 wire \u_cnt/_084_ ;
 wire \u_cnt/_086_ ;
 wire \u_cnt/_088_ ;
 wire \u_cnt/_090_ ;
 wire \u_cnt/_093_ ;
 wire \u_cnt/_094_ ;
 wire \u_cnt/_095_ ;
 wire \u_cnt/_096_ ;
 wire \u_cnt/_097_ ;
 wire \u_cnt/_099_ ;
 wire \u_cnt/_100_ ;
 wire \u_cnt/_101_ ;
 wire \u_cnt/_102_ ;
 wire \u_cnt/_103_ ;
 wire \u_cnt/_104_ ;
 wire \u_cnt/_105_ ;
 wire \u_cnt/_106_ ;
 wire \u_cnt/gate_s1 ;
 wire \u_cnt/gate_s2 ;
 wire \u_cnt/running ;
 wire [23:0] \cal_r[0] ;
 wire [23:0] \cal_r[1] ;
 wire [23:0] \cal_r[2] ;
 wire [23:0] \cal_r[3] ;
 wire [23:0] \cal_r[4] ;
 wire [23:0] cnt_o;
 wire [23:0] \count_r[0] ;
 wire [23:0] \count_r[1] ;
 wire [23:0] \count_r[2] ;
 wire [23:0] \count_r[3] ;
 wire [23:0] \count_r[4] ;
 wire [4:0] ctrl_k;
 wire [2:0] ctrl_sel;
 wire [31:0] gate_cnt;
 wire [4:0] k_q;
 wire [2:0] sel_q;

 sky130_fd_sc_hd__diode_2 ANTENNA_1 (.DIODE(clk_ref));
 sky130_fd_sc_hd__diode_2 ANTENNA_2 (.DIODE(osc[3]));
 sky130_fd_sc_hd__clkbuf_1 _0783_ (.A(addr[1]),
    .X(_0518_));
 sky130_fd_sc_hd__clkbuf_1 _0784_ (.A(addr[2]),
    .X(_0519_));
 sky130_fd_sc_hd__buf_2 _0785_ (.A(addr[0]),
    .X(_0520_));
 sky130_fd_sc_hd__a31oi_1 _0786_ (.A1(_0520_),
    .A2(_0518_),
    .A3(_0519_),
    .B1(addr[3]),
    .Y(_0521_));
 sky130_fd_sc_hd__o21ai_0 _0787_ (.A1(_0518_),
    .A2(_0519_),
    .B1(_0521_),
    .Y(_0522_));
 sky130_fd_sc_hd__and3b_1 _0789_ (.A_N(_0518_),
    .B(_0519_),
    .C(_0520_),
    .X(_0524_));
 sky130_fd_sc_hd__nand2_1 _0792_ (.A(_0520_),
    .B(_0518_),
    .Y(_0527_));
 sky130_fd_sc_hd__xor2_1 _0793_ (.A(_0519_),
    .B(_0527_),
    .X(_0528_));
 sky130_fd_sc_hd__nand2_1 _0795_ (.A(\count_r[0] [22]),
    .B(net11),
    .Y(_0530_));
 sky130_fd_sc_hd__nor2_1 _0796_ (.A(_0519_),
    .B(_0527_),
    .Y(_0531_));
 sky130_fd_sc_hd__nor3b_1 _0798_ (.A(_0520_),
    .B(_0518_),
    .C_N(addr[2]),
    .Y(_0533_));
 sky130_fd_sc_hd__and3b_1 _0800_ (.A_N(_0520_),
    .B(_0518_),
    .C(_0519_),
    .X(_0535_));
 sky130_fd_sc_hd__a222oi_1 _0803_ (.A1(\count_r[1] [22]),
    .A2(net10),
    .B1(net16),
    .B2(\count_r[2] [22]),
    .C1(_0535_),
    .C2(\count_r[4] [22]),
    .Y(_0538_));
 sky130_fd_sc_hd__nand2_1 _0804_ (.A(_0530_),
    .B(_0538_),
    .Y(_0539_));
 sky130_fd_sc_hd__a21oi_1 _0805_ (.A1(\count_r[3] [22]),
    .A2(_0524_),
    .B1(_0539_),
    .Y(_0540_));
 sky130_fd_sc_hd__o21ai_0 _0806_ (.A1(_0520_),
    .A2(_0518_),
    .B1(_0519_),
    .Y(_0541_));
 sky130_fd_sc_hd__nand2_1 _0807_ (.A(addr[3]),
    .B(_0541_),
    .Y(_0542_));
 sky130_fd_sc_hd__or3_4 _0812_ (.A(_0520_),
    .B(addr[1]),
    .C(addr[2]),
    .X(_0547_));
 sky130_fd_sc_hd__nand2_1 _0813_ (.A(_0541_),
    .B(_0547_),
    .Y(_0548_));
 sky130_fd_sc_hd__nand2_1 _0815_ (.A(\cal_r[0] [22]),
    .B(_0548_),
    .Y(_0550_));
 sky130_fd_sc_hd__nor3b_1 _0816_ (.A(_0518_),
    .B(_0519_),
    .C_N(_0520_),
    .Y(_0551_));
 sky130_fd_sc_hd__nor3b_1 _0818_ (.A(_0520_),
    .B(_0519_),
    .C_N(_0518_),
    .Y(_0553_));
 sky130_fd_sc_hd__a222oi_1 _0822_ (.A1(\cal_r[1] [22]),
    .A2(net14),
    .B1(net13),
    .B2(\cal_r[2] [22]),
    .C1(\cal_r[4] [22]),
    .C2(net16),
    .Y(_0557_));
 sky130_fd_sc_hd__nand2_1 _0823_ (.A(_0550_),
    .B(_0557_),
    .Y(_0558_));
 sky130_fd_sc_hd__a21oi_1 _0824_ (.A1(\cal_r[3] [22]),
    .A2(net10),
    .B1(_0558_),
    .Y(_0559_));
 sky130_fd_sc_hd__o22ai_1 _0825_ (.A1(net12),
    .A2(_0540_),
    .B1(_0542_),
    .B2(_0559_),
    .Y(rdata[22]));
 sky130_fd_sc_hd__nand2_1 _0826_ (.A(\count_r[0] [21]),
    .B(net11),
    .Y(_0560_));
 sky130_fd_sc_hd__a222oi_1 _0828_ (.A1(\count_r[4] [21]),
    .A2(_0535_),
    .B1(_0524_),
    .B2(\count_r[3] [21]),
    .C1(\count_r[2] [21]),
    .C2(net16),
    .Y(_0562_));
 sky130_fd_sc_hd__nand2_1 _0829_ (.A(_0560_),
    .B(_0562_),
    .Y(_0563_));
 sky130_fd_sc_hd__a21oi_1 _0830_ (.A1(\count_r[1] [21]),
    .A2(net10),
    .B1(_0563_),
    .Y(_0564_));
 sky130_fd_sc_hd__nand2_1 _0831_ (.A(\cal_r[0] [21]),
    .B(_0548_),
    .Y(_0565_));
 sky130_fd_sc_hd__a222oi_1 _0834_ (.A1(\cal_r[4] [21]),
    .A2(net16),
    .B1(net13),
    .B2(\cal_r[2] [21]),
    .C1(net15),
    .C2(\cal_r[1] [21]),
    .Y(_0568_));
 sky130_fd_sc_hd__nand2_1 _0835_ (.A(_0565_),
    .B(_0568_),
    .Y(_0569_));
 sky130_fd_sc_hd__a21oi_1 _0836_ (.A1(\cal_r[3] [21]),
    .A2(net10),
    .B1(_0569_),
    .Y(_0570_));
 sky130_fd_sc_hd__o22ai_1 _0838_ (.A1(net12),
    .A2(_0564_),
    .B1(_0570_),
    .B2(_0542_),
    .Y(rdata[21]));
 sky130_fd_sc_hd__nand2_1 _0840_ (.A(\count_r[0] [20]),
    .B(net11),
    .Y(_0573_));
 sky130_fd_sc_hd__a222oi_1 _0841_ (.A1(\count_r[2] [20]),
    .A2(net16),
    .B1(_0535_),
    .B2(\count_r[4] [20]),
    .C1(\count_r[3] [20]),
    .C2(_0524_),
    .Y(_0574_));
 sky130_fd_sc_hd__nand2_1 _0842_ (.A(_0573_),
    .B(_0574_),
    .Y(_0575_));
 sky130_fd_sc_hd__a21oi_1 _0843_ (.A1(\count_r[1] [20]),
    .A2(net10),
    .B1(_0575_),
    .Y(_0576_));
 sky130_fd_sc_hd__nand2_1 _0845_ (.A(\cal_r[0] [20]),
    .B(_0548_),
    .Y(_0578_));
 sky130_fd_sc_hd__a222oi_1 _0848_ (.A1(\cal_r[3] [20]),
    .A2(net10),
    .B1(net14),
    .B2(\cal_r[1] [20]),
    .C1(net13),
    .C2(\cal_r[2] [20]),
    .Y(_0581_));
 sky130_fd_sc_hd__nand2_1 _0849_ (.A(_0578_),
    .B(_0581_),
    .Y(_0582_));
 sky130_fd_sc_hd__a21oi_1 _0850_ (.A1(\cal_r[4] [20]),
    .A2(net16),
    .B1(_0582_),
    .Y(_0583_));
 sky130_fd_sc_hd__o22ai_1 _0851_ (.A1(net12),
    .A2(_0576_),
    .B1(_0583_),
    .B2(_0542_),
    .Y(rdata[20]));
 sky130_fd_sc_hd__nand2_1 _0852_ (.A(\count_r[3] [19]),
    .B(_0524_),
    .Y(_0584_));
 sky130_fd_sc_hd__a222oi_1 _0853_ (.A1(\count_r[1] [19]),
    .A2(net10),
    .B1(net16),
    .B2(\count_r[2] [19]),
    .C1(_0535_),
    .C2(\count_r[4] [19]),
    .Y(_0585_));
 sky130_fd_sc_hd__nand2_1 _0854_ (.A(_0584_),
    .B(_0585_),
    .Y(_0586_));
 sky130_fd_sc_hd__a21oi_1 _0855_ (.A1(\count_r[0] [19]),
    .A2(net11),
    .B1(_0586_),
    .Y(_0587_));
 sky130_fd_sc_hd__nand2_1 _0856_ (.A(\cal_r[0] [19]),
    .B(_0548_),
    .Y(_0588_));
 sky130_fd_sc_hd__a222oi_1 _0857_ (.A1(\cal_r[3] [19]),
    .A2(net10),
    .B1(net15),
    .B2(\cal_r[1] [19]),
    .C1(net16),
    .C2(\cal_r[4] [19]),
    .Y(_0589_));
 sky130_fd_sc_hd__nand2_1 _0858_ (.A(_0588_),
    .B(_0589_),
    .Y(_0590_));
 sky130_fd_sc_hd__a21oi_1 _0859_ (.A1(\cal_r[2] [19]),
    .A2(net13),
    .B1(_0590_),
    .Y(_0591_));
 sky130_fd_sc_hd__o22ai_1 _0860_ (.A1(net12),
    .A2(_0587_),
    .B1(_0591_),
    .B2(_0542_),
    .Y(rdata[19]));
 sky130_fd_sc_hd__nand2_1 _0861_ (.A(\count_r[2] [18]),
    .B(net16),
    .Y(_0592_));
 sky130_fd_sc_hd__a222oi_1 _0863_ (.A1(\count_r[1] [18]),
    .A2(net10),
    .B1(_0535_),
    .B2(\count_r[4] [18]),
    .C1(_0524_),
    .C2(\count_r[3] [18]),
    .Y(_0594_));
 sky130_fd_sc_hd__nand2_1 _0864_ (.A(_0592_),
    .B(_0594_),
    .Y(_0595_));
 sky130_fd_sc_hd__a21oi_1 _0865_ (.A1(\count_r[0] [18]),
    .A2(net11),
    .B1(_0595_),
    .Y(_0596_));
 sky130_fd_sc_hd__nand2_1 _0866_ (.A(\cal_r[0] [18]),
    .B(_0548_),
    .Y(_0597_));
 sky130_fd_sc_hd__a222oi_1 _0867_ (.A1(\cal_r[1] [18]),
    .A2(net15),
    .B1(net13),
    .B2(\cal_r[2] [18]),
    .C1(\cal_r[4] [18]),
    .C2(net16),
    .Y(_0598_));
 sky130_fd_sc_hd__nand2_1 _0868_ (.A(_0597_),
    .B(_0598_),
    .Y(_0599_));
 sky130_fd_sc_hd__a21oi_1 _0869_ (.A1(\cal_r[3] [18]),
    .A2(net10),
    .B1(_0599_),
    .Y(_0600_));
 sky130_fd_sc_hd__o22ai_1 _0870_ (.A1(net12),
    .A2(_0596_),
    .B1(_0600_),
    .B2(_0542_),
    .Y(rdata[18]));
 sky130_fd_sc_hd__nand2_1 _0871_ (.A(\count_r[0] [17]),
    .B(net11),
    .Y(_0601_));
 sky130_fd_sc_hd__a222oi_1 _0872_ (.A1(\count_r[1] [17]),
    .A2(net10),
    .B1(_0535_),
    .B2(\count_r[4] [17]),
    .C1(_0524_),
    .C2(\count_r[3] [17]),
    .Y(_0602_));
 sky130_fd_sc_hd__nand2_1 _0873_ (.A(_0601_),
    .B(_0602_),
    .Y(_0603_));
 sky130_fd_sc_hd__a21oi_1 _0874_ (.A1(\count_r[2] [17]),
    .A2(net16),
    .B1(_0603_),
    .Y(_0604_));
 sky130_fd_sc_hd__nand2_1 _0875_ (.A(\cal_r[0] [17]),
    .B(_0548_),
    .Y(_0605_));
 sky130_fd_sc_hd__a222oi_1 _0876_ (.A1(\cal_r[3] [17]),
    .A2(net10),
    .B1(net15),
    .B2(\cal_r[1] [17]),
    .C1(\cal_r[2] [17]),
    .C2(net13),
    .Y(_0606_));
 sky130_fd_sc_hd__nand2_1 _0877_ (.A(_0605_),
    .B(_0606_),
    .Y(_0607_));
 sky130_fd_sc_hd__a21oi_1 _0878_ (.A1(\cal_r[4] [17]),
    .A2(net16),
    .B1(_0607_),
    .Y(_0608_));
 sky130_fd_sc_hd__o22ai_1 _0879_ (.A1(net12),
    .A2(_0604_),
    .B1(_0608_),
    .B2(_0542_),
    .Y(rdata[17]));
 sky130_fd_sc_hd__nand2_1 _0880_ (.A(\count_r[0] [16]),
    .B(net11),
    .Y(_0609_));
 sky130_fd_sc_hd__a222oi_1 _0881_ (.A1(\count_r[1] [16]),
    .A2(net10),
    .B1(_0535_),
    .B2(\count_r[4] [16]),
    .C1(_0524_),
    .C2(\count_r[3] [16]),
    .Y(_0610_));
 sky130_fd_sc_hd__nand2_1 _0882_ (.A(_0609_),
    .B(_0610_),
    .Y(_0611_));
 sky130_fd_sc_hd__a21oi_1 _0883_ (.A1(\count_r[2] [16]),
    .A2(net16),
    .B1(_0611_),
    .Y(_0612_));
 sky130_fd_sc_hd__nand2_1 _0884_ (.A(\cal_r[0] [16]),
    .B(_0548_),
    .Y(_0613_));
 sky130_fd_sc_hd__a222oi_1 _0885_ (.A1(\cal_r[1] [16]),
    .A2(net15),
    .B1(net13),
    .B2(\cal_r[2] [16]),
    .C1(\cal_r[4] [16]),
    .C2(net16),
    .Y(_0614_));
 sky130_fd_sc_hd__nand2_1 _0886_ (.A(_0613_),
    .B(_0614_),
    .Y(_0615_));
 sky130_fd_sc_hd__a21oi_1 _0887_ (.A1(\cal_r[3] [16]),
    .A2(net10),
    .B1(_0615_),
    .Y(_0616_));
 sky130_fd_sc_hd__o22ai_1 _0888_ (.A1(net12),
    .A2(_0612_),
    .B1(_0616_),
    .B2(_0542_),
    .Y(rdata[16]));
 sky130_fd_sc_hd__nand2_1 _0889_ (.A(\count_r[2] [15]),
    .B(net16),
    .Y(_0617_));
 sky130_fd_sc_hd__a222oi_1 _0890_ (.A1(\count_r[1] [15]),
    .A2(net10),
    .B1(_0535_),
    .B2(\count_r[4] [15]),
    .C1(_0524_),
    .C2(\count_r[3] [15]),
    .Y(_0618_));
 sky130_fd_sc_hd__nand2_1 _0891_ (.A(_0617_),
    .B(_0618_),
    .Y(_0619_));
 sky130_fd_sc_hd__a21oi_1 _0892_ (.A1(\count_r[0] [15]),
    .A2(net11),
    .B1(_0619_),
    .Y(_0620_));
 sky130_fd_sc_hd__nand2_1 _0893_ (.A(\cal_r[0] [15]),
    .B(_0548_),
    .Y(_0621_));
 sky130_fd_sc_hd__a222oi_1 _0894_ (.A1(\cal_r[3] [15]),
    .A2(net10),
    .B1(net15),
    .B2(\cal_r[1] [15]),
    .C1(net13),
    .C2(\cal_r[2] [15]),
    .Y(_0622_));
 sky130_fd_sc_hd__nand2_1 _0895_ (.A(_0621_),
    .B(_0622_),
    .Y(_0623_));
 sky130_fd_sc_hd__a21oi_1 _0896_ (.A1(\cal_r[4] [15]),
    .A2(net16),
    .B1(_0623_),
    .Y(_0624_));
 sky130_fd_sc_hd__o22ai_1 _0897_ (.A1(net12),
    .A2(_0620_),
    .B1(_0624_),
    .B2(_0542_),
    .Y(rdata[15]));
 sky130_fd_sc_hd__nand2_1 _0898_ (.A(\count_r[0] [14]),
    .B(net11),
    .Y(_0625_));
 sky130_fd_sc_hd__a222oi_1 _0899_ (.A1(\count_r[1] [14]),
    .A2(net10),
    .B1(_0535_),
    .B2(\count_r[4] [14]),
    .C1(_0524_),
    .C2(\count_r[3] [14]),
    .Y(_0626_));
 sky130_fd_sc_hd__nand2_1 _0900_ (.A(_0625_),
    .B(_0626_),
    .Y(_0627_));
 sky130_fd_sc_hd__a21oi_1 _0901_ (.A1(\count_r[2] [14]),
    .A2(net16),
    .B1(_0627_),
    .Y(_0628_));
 sky130_fd_sc_hd__nand2_1 _0902_ (.A(\cal_r[0] [14]),
    .B(_0548_),
    .Y(_0629_));
 sky130_fd_sc_hd__a222oi_1 _0903_ (.A1(\cal_r[4] [14]),
    .A2(net16),
    .B1(net13),
    .B2(\cal_r[2] [14]),
    .C1(\cal_r[3] [14]),
    .C2(net10),
    .Y(_0630_));
 sky130_fd_sc_hd__nand2_1 _0904_ (.A(_0629_),
    .B(_0630_),
    .Y(_0631_));
 sky130_fd_sc_hd__a21oi_1 _0905_ (.A1(\cal_r[1] [14]),
    .A2(net15),
    .B1(_0631_),
    .Y(_0632_));
 sky130_fd_sc_hd__o22ai_1 _0906_ (.A1(net12),
    .A2(_0628_),
    .B1(_0632_),
    .B2(_0542_),
    .Y(rdata[14]));
 sky130_fd_sc_hd__nand2_1 _0907_ (.A(\count_r[0] [13]),
    .B(net11),
    .Y(_0633_));
 sky130_fd_sc_hd__a222oi_1 _0908_ (.A1(\count_r[1] [13]),
    .A2(net10),
    .B1(_0535_),
    .B2(\count_r[4] [13]),
    .C1(_0524_),
    .C2(\count_r[3] [13]),
    .Y(_0634_));
 sky130_fd_sc_hd__nand2_1 _0909_ (.A(_0633_),
    .B(_0634_),
    .Y(_0635_));
 sky130_fd_sc_hd__a21oi_1 _0910_ (.A1(\count_r[2] [13]),
    .A2(net16),
    .B1(_0635_),
    .Y(_0636_));
 sky130_fd_sc_hd__nand2_1 _0911_ (.A(\cal_r[0] [13]),
    .B(_0548_),
    .Y(_0637_));
 sky130_fd_sc_hd__a222oi_1 _0912_ (.A1(\cal_r[1] [13]),
    .A2(net15),
    .B1(net13),
    .B2(\cal_r[2] [13]),
    .C1(\cal_r[4] [13]),
    .C2(net16),
    .Y(_0638_));
 sky130_fd_sc_hd__nand2_1 _0913_ (.A(_0637_),
    .B(_0638_),
    .Y(_0639_));
 sky130_fd_sc_hd__a21oi_1 _0914_ (.A1(\cal_r[3] [13]),
    .A2(net10),
    .B1(_0639_),
    .Y(_0640_));
 sky130_fd_sc_hd__o22ai_1 _0915_ (.A1(net12),
    .A2(_0636_),
    .B1(_0640_),
    .B2(_0542_),
    .Y(rdata[13]));
 sky130_fd_sc_hd__nand2_1 _0917_ (.A(\count_r[4] [12]),
    .B(_0535_),
    .Y(_0642_));
 sky130_fd_sc_hd__a222oi_1 _0918_ (.A1(\count_r[1] [12]),
    .A2(net10),
    .B1(net16),
    .B2(\count_r[2] [12]),
    .C1(_0524_),
    .C2(\count_r[3] [12]),
    .Y(_0643_));
 sky130_fd_sc_hd__nand2_1 _0919_ (.A(_0642_),
    .B(_0643_),
    .Y(_0644_));
 sky130_fd_sc_hd__a21oi_1 _0920_ (.A1(\count_r[0] [12]),
    .A2(net11),
    .B1(_0644_),
    .Y(_0645_));
 sky130_fd_sc_hd__nand2_1 _0922_ (.A(\cal_r[0] [12]),
    .B(_0548_),
    .Y(_0647_));
 sky130_fd_sc_hd__a222oi_1 _0923_ (.A1(\cal_r[1] [12]),
    .A2(net14),
    .B1(net13),
    .B2(\cal_r[2] [12]),
    .C1(\cal_r[4] [12]),
    .C2(net16),
    .Y(_0648_));
 sky130_fd_sc_hd__nand2_1 _0924_ (.A(_0647_),
    .B(_0648_),
    .Y(_0649_));
 sky130_fd_sc_hd__a21oi_1 _0925_ (.A1(\cal_r[3] [12]),
    .A2(net9),
    .B1(_0649_),
    .Y(_0650_));
 sky130_fd_sc_hd__o22ai_1 _0926_ (.A1(net12),
    .A2(_0645_),
    .B1(_0650_),
    .B2(_0542_),
    .Y(rdata[12]));
 sky130_fd_sc_hd__nand2_1 _0927_ (.A(\count_r[3] [11]),
    .B(_0524_),
    .Y(_0651_));
 sky130_fd_sc_hd__a222oi_1 _0928_ (.A1(\count_r[2] [11]),
    .A2(net16),
    .B1(_0535_),
    .B2(\count_r[4] [11]),
    .C1(\count_r[1] [11]),
    .C2(net9),
    .Y(_0652_));
 sky130_fd_sc_hd__nand2_1 _0929_ (.A(_0651_),
    .B(_0652_),
    .Y(_0653_));
 sky130_fd_sc_hd__a21oi_1 _0930_ (.A1(\count_r[0] [11]),
    .A2(net11),
    .B1(_0653_),
    .Y(_0654_));
 sky130_fd_sc_hd__nand2_1 _0931_ (.A(\cal_r[0] [11]),
    .B(_0548_),
    .Y(_0655_));
 sky130_fd_sc_hd__a222oi_1 _0932_ (.A1(\cal_r[3] [11]),
    .A2(net10),
    .B1(net14),
    .B2(\cal_r[1] [11]),
    .C1(net13),
    .C2(\cal_r[2] [11]),
    .Y(_0656_));
 sky130_fd_sc_hd__nand2_1 _0933_ (.A(_0655_),
    .B(_0656_),
    .Y(_0657_));
 sky130_fd_sc_hd__a21oi_1 _0934_ (.A1(\cal_r[4] [11]),
    .A2(net16),
    .B1(_0657_),
    .Y(_0658_));
 sky130_fd_sc_hd__o22ai_1 _0935_ (.A1(net12),
    .A2(_0654_),
    .B1(_0658_),
    .B2(_0542_),
    .Y(rdata[11]));
 sky130_fd_sc_hd__nand2_1 _0936_ (.A(\count_r[4] [10]),
    .B(_0535_),
    .Y(_0659_));
 sky130_fd_sc_hd__a222oi_1 _0937_ (.A1(\count_r[1] [10]),
    .A2(net10),
    .B1(net16),
    .B2(\count_r[2] [10]),
    .C1(_0524_),
    .C2(\count_r[3] [10]),
    .Y(_0660_));
 sky130_fd_sc_hd__nand2_1 _0938_ (.A(_0659_),
    .B(_0660_),
    .Y(_0661_));
 sky130_fd_sc_hd__a21oi_1 _0939_ (.A1(\count_r[0] [10]),
    .A2(net11),
    .B1(_0661_),
    .Y(_0662_));
 sky130_fd_sc_hd__nand2_1 _0940_ (.A(\cal_r[0] [10]),
    .B(_0548_),
    .Y(_0663_));
 sky130_fd_sc_hd__a222oi_1 _0941_ (.A1(\cal_r[3] [10]),
    .A2(net10),
    .B1(net13),
    .B2(\cal_r[2] [10]),
    .C1(net16),
    .C2(\cal_r[4] [10]),
    .Y(_0664_));
 sky130_fd_sc_hd__nand2_1 _0942_ (.A(_0663_),
    .B(_0664_),
    .Y(_0665_));
 sky130_fd_sc_hd__a21oi_1 _0943_ (.A1(\cal_r[1] [10]),
    .A2(net15),
    .B1(_0665_),
    .Y(_0666_));
 sky130_fd_sc_hd__o22ai_1 _0944_ (.A1(net12),
    .A2(_0662_),
    .B1(_0666_),
    .B2(_0542_),
    .Y(rdata[10]));
 sky130_fd_sc_hd__nand2_1 _0945_ (.A(\count_r[0] [9]),
    .B(net11),
    .Y(_0667_));
 sky130_fd_sc_hd__a222oi_1 _0946_ (.A1(\count_r[2] [9]),
    .A2(net16),
    .B1(_0524_),
    .B2(\count_r[3] [9]),
    .C1(\count_r[1] [9]),
    .C2(net9),
    .Y(_0668_));
 sky130_fd_sc_hd__nand2_1 _0947_ (.A(_0667_),
    .B(_0668_),
    .Y(_0669_));
 sky130_fd_sc_hd__a21oi_1 _0948_ (.A1(\count_r[4] [9]),
    .A2(_0535_),
    .B1(_0669_),
    .Y(_0670_));
 sky130_fd_sc_hd__nand2_1 _0949_ (.A(\cal_r[0] [9]),
    .B(_0548_),
    .Y(_0671_));
 sky130_fd_sc_hd__a222oi_1 _0950_ (.A1(\cal_r[3] [9]),
    .A2(net9),
    .B1(net14),
    .B2(\cal_r[1] [9]),
    .C1(net16),
    .C2(\cal_r[4] [9]),
    .Y(_0672_));
 sky130_fd_sc_hd__nand2_1 _0951_ (.A(_0671_),
    .B(_0672_),
    .Y(_0673_));
 sky130_fd_sc_hd__a21oi_1 _0952_ (.A1(\cal_r[2] [9]),
    .A2(net13),
    .B1(_0673_),
    .Y(_0674_));
 sky130_fd_sc_hd__o22ai_1 _0953_ (.A1(_0522_),
    .A2(_0670_),
    .B1(_0674_),
    .B2(_0542_),
    .Y(rdata[9]));
 sky130_fd_sc_hd__nand2_1 _0954_ (.A(\cal_r[0] [8]),
    .B(_0548_),
    .Y(_0675_));
 sky130_fd_sc_hd__a222oi_1 _0955_ (.A1(\cal_r[4] [8]),
    .A2(net16),
    .B1(net15),
    .B2(\cal_r[1] [8]),
    .C1(\cal_r[3] [8]),
    .C2(net9),
    .Y(_0676_));
 sky130_fd_sc_hd__nand2_1 _0956_ (.A(_0675_),
    .B(_0676_),
    .Y(_0677_));
 sky130_fd_sc_hd__a21oi_1 _0957_ (.A1(\cal_r[2] [8]),
    .A2(_0553_),
    .B1(_0677_),
    .Y(_0678_));
 sky130_fd_sc_hd__nor2_8 _0958_ (.A(addr[3]),
    .B(_0547_),
    .Y(_0679_));
 sky130_fd_sc_hd__nand2_1 _0959_ (.A(\count_r[0] [8]),
    .B(net11),
    .Y(_0680_));
 sky130_fd_sc_hd__nand2_1 _0960_ (.A(\count_r[4] [8]),
    .B(_0535_),
    .Y(_0681_));
 sky130_fd_sc_hd__a222oi_1 _0961_ (.A1(\count_r[2] [8]),
    .A2(net16),
    .B1(_0524_),
    .B2(\count_r[3] [8]),
    .C1(\count_r[1] [8]),
    .C2(net10),
    .Y(_0682_));
 sky130_fd_sc_hd__a31oi_1 _0962_ (.A1(_0680_),
    .A2(_0681_),
    .A3(_0682_),
    .B1(_0522_),
    .Y(_0683_));
 sky130_fd_sc_hd__a21oi_1 _0963_ (.A1(ctrl_k[4]),
    .A2(_0679_),
    .B1(_0683_),
    .Y(_0684_));
 sky130_fd_sc_hd__o21ai_0 _0964_ (.A1(_0542_),
    .A2(_0678_),
    .B1(_0684_),
    .Y(rdata[8]));
 sky130_fd_sc_hd__nand2_1 _0965_ (.A(\count_r[0] [7]),
    .B(net11),
    .Y(_0685_));
 sky130_fd_sc_hd__a222oi_1 _0966_ (.A1(\count_r[2] [7]),
    .A2(net16),
    .B1(_0535_),
    .B2(\count_r[4] [7]),
    .C1(_0524_),
    .C2(\count_r[3] [7]),
    .Y(_0686_));
 sky130_fd_sc_hd__nand2_1 _0967_ (.A(_0685_),
    .B(_0686_),
    .Y(_0687_));
 sky130_fd_sc_hd__a21oi_1 _0968_ (.A1(\count_r[1] [7]),
    .A2(net9),
    .B1(_0687_),
    .Y(_0688_));
 sky130_fd_sc_hd__nand2_1 _0969_ (.A(\cal_r[0] [7]),
    .B(_0548_),
    .Y(_0689_));
 sky130_fd_sc_hd__nand2_1 _0970_ (.A(\cal_r[3] [7]),
    .B(net9),
    .Y(_0690_));
 sky130_fd_sc_hd__a222oi_1 _0971_ (.A1(\cal_r[4] [7]),
    .A2(net16),
    .B1(net14),
    .B2(\cal_r[1] [7]),
    .C1(net13),
    .C2(\cal_r[2] [7]),
    .Y(_0691_));
 sky130_fd_sc_hd__a31oi_1 _0972_ (.A1(_0689_),
    .A2(_0690_),
    .A3(_0691_),
    .B1(_0542_),
    .Y(_0692_));
 sky130_fd_sc_hd__a21oi_1 _0973_ (.A1(ctrl_k[3]),
    .A2(_0679_),
    .B1(_0692_),
    .Y(_0693_));
 sky130_fd_sc_hd__o21ai_0 _0974_ (.A1(_0522_),
    .A2(_0688_),
    .B1(_0693_),
    .Y(rdata[7]));
 sky130_fd_sc_hd__nand2_1 _0975_ (.A(\count_r[2] [6]),
    .B(net16),
    .Y(_0694_));
 sky130_fd_sc_hd__a222oi_1 _0976_ (.A1(\count_r[1] [6]),
    .A2(net9),
    .B1(_0524_),
    .B2(\count_r[3] [6]),
    .C1(_0535_),
    .C2(\count_r[4] [6]),
    .Y(_0695_));
 sky130_fd_sc_hd__nand2_1 _0977_ (.A(_0694_),
    .B(_0695_),
    .Y(_0696_));
 sky130_fd_sc_hd__a21oi_1 _0978_ (.A1(\count_r[0] [6]),
    .A2(net11),
    .B1(_0696_),
    .Y(_0697_));
 sky130_fd_sc_hd__a22oi_1 _0979_ (.A1(\cal_r[3] [6]),
    .A2(net9),
    .B1(_0548_),
    .B2(\cal_r[0] [6]),
    .Y(_0698_));
 sky130_fd_sc_hd__a222oi_1 _0980_ (.A1(\cal_r[1] [6]),
    .A2(net14),
    .B1(net13),
    .B2(\cal_r[2] [6]),
    .C1(\cal_r[4] [6]),
    .C2(net16),
    .Y(_0699_));
 sky130_fd_sc_hd__a21oi_1 _0981_ (.A1(_0698_),
    .A2(_0699_),
    .B1(_0542_),
    .Y(_0700_));
 sky130_fd_sc_hd__a21oi_1 _0982_ (.A1(ctrl_k[2]),
    .A2(_0679_),
    .B1(_0700_),
    .Y(_0701_));
 sky130_fd_sc_hd__o21ai_0 _0983_ (.A1(_0522_),
    .A2(_0697_),
    .B1(_0701_),
    .Y(rdata[6]));
 sky130_fd_sc_hd__nand2_1 _0984_ (.A(\count_r[0] [5]),
    .B(net11),
    .Y(_0702_));
 sky130_fd_sc_hd__a222oi_1 _0985_ (.A1(\count_r[4] [5]),
    .A2(_0535_),
    .B1(_0524_),
    .B2(\count_r[3] [5]),
    .C1(\count_r[2] [5]),
    .C2(net16),
    .Y(_0703_));
 sky130_fd_sc_hd__nand2_1 _0986_ (.A(_0702_),
    .B(_0703_),
    .Y(_0704_));
 sky130_fd_sc_hd__a21oi_1 _0987_ (.A1(\count_r[1] [5]),
    .A2(net9),
    .B1(_0704_),
    .Y(_0705_));
 sky130_fd_sc_hd__a22oi_1 _0988_ (.A1(\cal_r[4] [5]),
    .A2(net16),
    .B1(_0548_),
    .B2(\cal_r[0] [5]),
    .Y(_0706_));
 sky130_fd_sc_hd__a222oi_1 _0989_ (.A1(\cal_r[3] [5]),
    .A2(net9),
    .B1(net14),
    .B2(\cal_r[1] [5]),
    .C1(net13),
    .C2(\cal_r[2] [5]),
    .Y(_0707_));
 sky130_fd_sc_hd__a21oi_1 _0990_ (.A1(_0706_),
    .A2(_0707_),
    .B1(_0542_),
    .Y(_0708_));
 sky130_fd_sc_hd__a21oi_1 _0991_ (.A1(ctrl_k[1]),
    .A2(_0679_),
    .B1(_0708_),
    .Y(_0709_));
 sky130_fd_sc_hd__o21ai_0 _0992_ (.A1(_0522_),
    .A2(_0705_),
    .B1(_0709_),
    .Y(rdata[5]));
 sky130_fd_sc_hd__nand2_1 _0993_ (.A(\count_r[0] [4]),
    .B(net11),
    .Y(_0710_));
 sky130_fd_sc_hd__a222oi_1 _0994_ (.A1(\count_r[4] [4]),
    .A2(_0535_),
    .B1(_0524_),
    .B2(\count_r[3] [4]),
    .C1(\count_r[1] [4]),
    .C2(net9),
    .Y(_0711_));
 sky130_fd_sc_hd__nand2_1 _0995_ (.A(_0710_),
    .B(_0711_),
    .Y(_0712_));
 sky130_fd_sc_hd__a21oi_1 _0996_ (.A1(\count_r[2] [4]),
    .A2(net16),
    .B1(_0712_),
    .Y(_0713_));
 sky130_fd_sc_hd__nand2_1 _0997_ (.A(\cal_r[0] [4]),
    .B(_0548_),
    .Y(_0714_));
 sky130_fd_sc_hd__nand2_1 _0998_ (.A(\cal_r[3] [4]),
    .B(net9),
    .Y(_0715_));
 sky130_fd_sc_hd__a222oi_1 _0999_ (.A1(\cal_r[4] [4]),
    .A2(net16),
    .B1(net14),
    .B2(\cal_r[1] [4]),
    .C1(\cal_r[2] [4]),
    .C2(net13),
    .Y(_0716_));
 sky130_fd_sc_hd__a31oi_1 _1000_ (.A1(_0714_),
    .A2(_0715_),
    .A3(_0716_),
    .B1(_0542_),
    .Y(_0717_));
 sky130_fd_sc_hd__a21oi_1 _1001_ (.A1(ctrl_k[0]),
    .A2(_0679_),
    .B1(_0717_),
    .Y(_0718_));
 sky130_fd_sc_hd__o21ai_0 _1002_ (.A1(_0522_),
    .A2(_0713_),
    .B1(_0718_),
    .Y(rdata[4]));
 sky130_fd_sc_hd__nand2_1 _1003_ (.A(\count_r[2] [3]),
    .B(net16),
    .Y(_0719_));
 sky130_fd_sc_hd__a222oi_1 _1004_ (.A1(\count_r[1] [3]),
    .A2(net9),
    .B1(_0535_),
    .B2(\count_r[4] [3]),
    .C1(\count_r[3] [3]),
    .C2(_0524_),
    .Y(_0720_));
 sky130_fd_sc_hd__nand2_1 _1005_ (.A(_0719_),
    .B(_0720_),
    .Y(_0721_));
 sky130_fd_sc_hd__a21oi_1 _1006_ (.A1(\count_r[0] [3]),
    .A2(net11),
    .B1(_0721_),
    .Y(_0722_));
 sky130_fd_sc_hd__a22oi_1 _1007_ (.A1(\cal_r[0] [3]),
    .A2(_0548_),
    .B1(net13),
    .B2(\cal_r[2] [3]),
    .Y(_0723_));
 sky130_fd_sc_hd__a222oi_1 _1008_ (.A1(\cal_r[3] [3]),
    .A2(net9),
    .B1(net14),
    .B2(\cal_r[1] [3]),
    .C1(net16),
    .C2(\cal_r[4] [3]),
    .Y(_0724_));
 sky130_fd_sc_hd__a21oi_1 _1009_ (.A1(_0723_),
    .A2(_0724_),
    .B1(_0542_),
    .Y(_0725_));
 sky130_fd_sc_hd__a21oi_1 _1010_ (.A1(ctrl_sel[2]),
    .A2(_0679_),
    .B1(_0725_),
    .Y(_0726_));
 sky130_fd_sc_hd__o21ai_0 _1011_ (.A1(_0522_),
    .A2(_0722_),
    .B1(_0726_),
    .Y(rdata[3]));
 sky130_fd_sc_hd__a22oi_1 _1012_ (.A1(\count_r[0] [2]),
    .A2(net11),
    .B1(_0524_),
    .B2(\count_r[3] [2]),
    .Y(_0727_));
 sky130_fd_sc_hd__a222oi_1 _1013_ (.A1(\count_r[1] [2]),
    .A2(net10),
    .B1(net16),
    .B2(\count_r[2] [2]),
    .C1(_0535_),
    .C2(\count_r[4] [2]),
    .Y(_0728_));
 sky130_fd_sc_hd__a21oi_1 _1014_ (.A1(_0727_),
    .A2(_0728_),
    .B1(_0522_),
    .Y(_0729_));
 sky130_fd_sc_hd__a21oi_1 _1015_ (.A1(ctrl_sel[1]),
    .A2(_0679_),
    .B1(_0729_),
    .Y(_0730_));
 sky130_fd_sc_hd__nor2b_1 _1016_ (.A(addr[3]),
    .B_N(net15),
    .Y(_0731_));
 sky130_fd_sc_hd__a22oi_1 _1017_ (.A1(\cal_r[3] [2]),
    .A2(net10),
    .B1(_0548_),
    .B2(\cal_r[0] [2]),
    .Y(_0732_));
 sky130_fd_sc_hd__a222oi_1 _1018_ (.A1(\cal_r[1] [2]),
    .A2(net15),
    .B1(_0553_),
    .B2(\cal_r[2] [2]),
    .C1(\cal_r[4] [2]),
    .C2(net16),
    .Y(_0733_));
 sky130_fd_sc_hd__a21oi_1 _1019_ (.A1(_0732_),
    .A2(_0733_),
    .B1(_0542_),
    .Y(_0734_));
 sky130_fd_sc_hd__a21oi_1 _1020_ (.A1(ovf_r),
    .A2(_0731_),
    .B1(_0734_),
    .Y(_0735_));
 sky130_fd_sc_hd__nand2_1 _1021_ (.A(_0730_),
    .B(_0735_),
    .Y(rdata[2]));
 sky130_fd_sc_hd__nand2_1 _1022_ (.A(\cal_r[0] [1]),
    .B(_0548_),
    .Y(_0736_));
 sky130_fd_sc_hd__a222oi_1 _1023_ (.A1(\cal_r[3] [1]),
    .A2(net9),
    .B1(net16),
    .B2(\cal_r[4] [1]),
    .C1(net14),
    .C2(\cal_r[1] [1]),
    .Y(_0737_));
 sky130_fd_sc_hd__nand2_1 _1024_ (.A(_0736_),
    .B(_0737_),
    .Y(_0738_));
 sky130_fd_sc_hd__a21oi_1 _1025_ (.A1(\cal_r[2] [1]),
    .A2(net13),
    .B1(_0738_),
    .Y(_0739_));
 sky130_fd_sc_hd__a22oi_1 _1026_ (.A1(\count_r[1] [1]),
    .A2(net10),
    .B1(net11),
    .B2(\count_r[0] [1]),
    .Y(_0740_));
 sky130_fd_sc_hd__a222oi_1 _1027_ (.A1(\count_r[2] [1]),
    .A2(net16),
    .B1(_0535_),
    .B2(\count_r[4] [1]),
    .C1(_0524_),
    .C2(\count_r[3] [1]),
    .Y(_0741_));
 sky130_fd_sc_hd__a21oi_1 _1028_ (.A1(_0740_),
    .A2(_0741_),
    .B1(_0522_),
    .Y(_0742_));
 sky130_fd_sc_hd__a221oi_1 _1029_ (.A1(ctrl_sel[0]),
    .A2(_0679_),
    .B1(_0731_),
    .B2(done_r),
    .C1(_0742_),
    .Y(_0743_));
 sky130_fd_sc_hd__o21ai_0 _1030_ (.A1(_0542_),
    .A2(_0739_),
    .B1(_0743_),
    .Y(rdata[1]));
 sky130_fd_sc_hd__nand2_1 _1031_ (.A(\count_r[0] [0]),
    .B(net11),
    .Y(_0744_));
 sky130_fd_sc_hd__a222oi_1 _1032_ (.A1(\count_r[1] [0]),
    .A2(net10),
    .B1(_0524_),
    .B2(\count_r[3] [0]),
    .C1(net16),
    .C2(\count_r[2] [0]),
    .Y(_0745_));
 sky130_fd_sc_hd__nand2_1 _1033_ (.A(_0744_),
    .B(_0745_),
    .Y(_0746_));
 sky130_fd_sc_hd__a21oi_1 _1034_ (.A1(\count_r[4] [0]),
    .A2(_0535_),
    .B1(_0746_),
    .Y(_0747_));
 sky130_fd_sc_hd__a22oi_1 _1035_ (.A1(\cal_r[0] [0]),
    .A2(_0548_),
    .B1(net13),
    .B2(\cal_r[2] [0]),
    .Y(_0748_));
 sky130_fd_sc_hd__a222oi_1 _1036_ (.A1(\cal_r[3] [0]),
    .A2(net9),
    .B1(net16),
    .B2(\cal_r[4] [0]),
    .C1(net14),
    .C2(\cal_r[1] [0]),
    .Y(_0749_));
 sky130_fd_sc_hd__a21oi_1 _1037_ (.A1(_0748_),
    .A2(_0749_),
    .B1(_0542_),
    .Y(_0750_));
 sky130_fd_sc_hd__a21oi_1 _1038_ (.A1(busy_r),
    .A2(_0731_),
    .B1(_0750_),
    .Y(_0751_));
 sky130_fd_sc_hd__o21ai_0 _1039_ (.A1(net12),
    .A2(_0747_),
    .B1(_0751_),
    .Y(rdata[0]));
 sky130_fd_sc_hd__nand2_1 _1040_ (.A(\count_r[0] [23]),
    .B(net11),
    .Y(_0752_));
 sky130_fd_sc_hd__a222oi_1 _1041_ (.A1(\count_r[2] [23]),
    .A2(net16),
    .B1(_0535_),
    .B2(\count_r[4] [23]),
    .C1(\count_r[3] [23]),
    .C2(_0524_),
    .Y(_0753_));
 sky130_fd_sc_hd__nand2_1 _1042_ (.A(_0752_),
    .B(_0753_),
    .Y(_0754_));
 sky130_fd_sc_hd__a21oi_1 _1043_ (.A1(\count_r[1] [23]),
    .A2(net10),
    .B1(_0754_),
    .Y(_0755_));
 sky130_fd_sc_hd__nand2_1 _1044_ (.A(\cal_r[0] [23]),
    .B(_0548_),
    .Y(_0756_));
 sky130_fd_sc_hd__a222oi_1 _1045_ (.A1(\cal_r[4] [23]),
    .A2(net16),
    .B1(net14),
    .B2(\cal_r[1] [23]),
    .C1(\cal_r[2] [23]),
    .C2(net13),
    .Y(_0757_));
 sky130_fd_sc_hd__nand2_1 _1046_ (.A(_0756_),
    .B(_0757_),
    .Y(_0758_));
 sky130_fd_sc_hd__a21oi_1 _1047_ (.A1(\cal_r[3] [23]),
    .A2(net9),
    .B1(_0758_),
    .Y(_0759_));
 sky130_fd_sc_hd__o22ai_1 _1048_ (.A1(_0522_),
    .A2(_0755_),
    .B1(_0759_),
    .B2(_0542_),
    .Y(rdata[23]));
 sky130_fd_sc_hd__clkbuf_1 _1049_ (.A(we),
    .X(_0760_));
 sky130_fd_sc_hd__o21a_1 _1050_ (.A1(wdata[2]),
    .A2(wdata[1]),
    .B1(wdata[3]),
    .X(_0761_));
 sky130_fd_sc_hd__nor2_1 _1051_ (.A(busy_r),
    .B(_0761_),
    .Y(_0762_));
 sky130_fd_sc_hd__nand4_4 _1052_ (.A(_0760_),
    .B(wdata[0]),
    .C(_0679_),
    .D(_0762_),
    .Y(_0763_));
 sky130_fd_sc_hd__inv_1 _1054_ (.A(_0763_),
    .Y(start_ok));
 sky130_fd_sc_hd__nor3_1 _1055_ (.A(sel_q[0]),
    .B(sel_q[1]),
    .C(sel_q[2]),
    .Y(_0765_));
 sky130_fd_sc_hd__and4b_1 _1056_ (.A_N(sel_q[2]),
    .B(osc[3]),
    .C(sel_q[0]),
    .D(sel_q[1]),
    .X(_0766_));
 sky130_fd_sc_hd__a21oi_1 _1057_ (.A1(osc[0]),
    .A2(_0765_),
    .B1(_0766_),
    .Y(_0767_));
 sky130_fd_sc_hd__nor3b_1 _1058_ (.A(sel_q[1]),
    .B(sel_q[2]),
    .C_N(sel_q[0]),
    .Y(_0768_));
 sky130_fd_sc_hd__nand2_1 _1059_ (.A(osc[1]),
    .B(_0768_),
    .Y(_0769_));
 sky130_fd_sc_hd__nor2_1 _1060_ (.A(sel_q[0]),
    .B(sel_q[1]),
    .Y(_0770_));
 sky130_fd_sc_hd__nor3b_1 _1061_ (.A(sel_q[0]),
    .B(sel_q[2]),
    .C_N(sel_q[1]),
    .Y(_0771_));
 sky130_fd_sc_hd__a32oi_1 _1062_ (.A1(sel_q[2]),
    .A2(osc[4]),
    .A3(_0770_),
    .B1(_0771_),
    .B2(osc[2]),
    .Y(_0772_));
 sky130_fd_sc_hd__nand3_1 _1063_ (.A(_0767_),
    .B(_0769_),
    .C(_0772_),
    .Y(osc_sel_clk));
 sky130_fd_sc_hd__and2_1 _1064_ (.A(addr[3]),
    .B(_0541_),
    .X(_0773_));
 sky130_fd_sc_hd__nand3_1 _1065_ (.A(_0760_),
    .B(net16),
    .C(_0773_),
    .Y(_0774_));
 sky130_fd_sc_hd__mux2_2 _1067_ (.A0(wdata[12]),
    .A1(\cal_r[4] [12]),
    .S(_0774_),
    .X(_0000_));
 sky130_fd_sc_hd__mux2_2 _1068_ (.A0(wdata[11]),
    .A1(\cal_r[4] [11]),
    .S(_0774_),
    .X(_0001_));
 sky130_fd_sc_hd__mux2_2 _1069_ (.A0(wdata[10]),
    .A1(\cal_r[4] [10]),
    .S(_0774_),
    .X(_0002_));
 sky130_fd_sc_hd__mux2_2 _1070_ (.A0(wdata[9]),
    .A1(\cal_r[4] [9]),
    .S(_0774_),
    .X(_0003_));
 sky130_fd_sc_hd__mux2_2 _1071_ (.A0(wdata[8]),
    .A1(\cal_r[4] [8]),
    .S(_0774_),
    .X(_0004_));
 sky130_fd_sc_hd__mux2_2 _1072_ (.A0(wdata[7]),
    .A1(\cal_r[4] [7]),
    .S(_0774_),
    .X(_0005_));
 sky130_fd_sc_hd__mux2_2 _1073_ (.A0(wdata[6]),
    .A1(\cal_r[4] [6]),
    .S(_0774_),
    .X(_0006_));
 sky130_fd_sc_hd__mux2_2 _1074_ (.A0(wdata[5]),
    .A1(\cal_r[4] [5]),
    .S(_0774_),
    .X(_0007_));
 sky130_fd_sc_hd__mux2_2 _1075_ (.A0(wdata[4]),
    .A1(\cal_r[4] [4]),
    .S(_0774_),
    .X(_0008_));
 sky130_fd_sc_hd__mux2_2 _1076_ (.A0(wdata[3]),
    .A1(\cal_r[4] [3]),
    .S(_0774_),
    .X(_0009_));
 sky130_fd_sc_hd__mux2_2 _1078_ (.A0(wdata[2]),
    .A1(\cal_r[4] [2]),
    .S(_0774_),
    .X(_0010_));
 sky130_fd_sc_hd__mux2_2 _1079_ (.A0(wdata[1]),
    .A1(\cal_r[4] [1]),
    .S(_0774_),
    .X(_0011_));
 sky130_fd_sc_hd__mux2_2 _1080_ (.A0(wdata[0]),
    .A1(\cal_r[4] [0]),
    .S(_0774_),
    .X(_0012_));
 sky130_fd_sc_hd__nand3_1 _1081_ (.A(_0760_),
    .B(_0773_),
    .C(net13),
    .Y(_0777_));
 sky130_fd_sc_hd__mux2_2 _1083_ (.A0(wdata[22]),
    .A1(\cal_r[2] [22]),
    .S(_0777_),
    .X(_0013_));
 sky130_fd_sc_hd__mux2_2 _1084_ (.A0(wdata[21]),
    .A1(\cal_r[2] [21]),
    .S(_0777_),
    .X(_0014_));
 sky130_fd_sc_hd__mux2_2 _1085_ (.A0(wdata[20]),
    .A1(\cal_r[2] [20]),
    .S(_0777_),
    .X(_0015_));
 sky130_fd_sc_hd__mux2_2 _1086_ (.A0(wdata[19]),
    .A1(\cal_r[2] [19]),
    .S(_0777_),
    .X(_0016_));
 sky130_fd_sc_hd__mux2_2 _1087_ (.A0(wdata[18]),
    .A1(\cal_r[2] [18]),
    .S(_0777_),
    .X(_0017_));
 sky130_fd_sc_hd__mux2_2 _1088_ (.A0(wdata[17]),
    .A1(\cal_r[2] [17]),
    .S(_0777_),
    .X(_0018_));
 sky130_fd_sc_hd__mux2_2 _1089_ (.A0(wdata[16]),
    .A1(\cal_r[2] [16]),
    .S(_0777_),
    .X(_0019_));
 sky130_fd_sc_hd__mux2_2 _1090_ (.A0(wdata[15]),
    .A1(\cal_r[2] [15]),
    .S(_0777_),
    .X(_0020_));
 sky130_fd_sc_hd__mux2_2 _1091_ (.A0(wdata[14]),
    .A1(\cal_r[2] [14]),
    .S(_0777_),
    .X(_0021_));
 sky130_fd_sc_hd__mux2_2 _1092_ (.A0(wdata[13]),
    .A1(\cal_r[2] [13]),
    .S(_0777_),
    .X(_0022_));
 sky130_fd_sc_hd__mux2_2 _1094_ (.A0(wdata[12]),
    .A1(\cal_r[2] [12]),
    .S(_0777_),
    .X(_0023_));
 sky130_fd_sc_hd__mux2_2 _1095_ (.A0(wdata[11]),
    .A1(\cal_r[2] [11]),
    .S(_0777_),
    .X(_0024_));
 sky130_fd_sc_hd__mux2_2 _1096_ (.A0(wdata[10]),
    .A1(\cal_r[2] [10]),
    .S(_0777_),
    .X(_0025_));
 sky130_fd_sc_hd__mux2_2 _1097_ (.A0(wdata[9]),
    .A1(\cal_r[2] [9]),
    .S(_0777_),
    .X(_0026_));
 sky130_fd_sc_hd__mux2_2 _1098_ (.A0(wdata[8]),
    .A1(\cal_r[2] [8]),
    .S(_0777_),
    .X(_0027_));
 sky130_fd_sc_hd__mux2_2 _1099_ (.A0(wdata[7]),
    .A1(\cal_r[2] [7]),
    .S(_0777_),
    .X(_0028_));
 sky130_fd_sc_hd__mux2_2 _1100_ (.A0(wdata[6]),
    .A1(\cal_r[2] [6]),
    .S(_0777_),
    .X(_0029_));
 sky130_fd_sc_hd__mux2_2 _1101_ (.A0(wdata[5]),
    .A1(\cal_r[2] [5]),
    .S(_0777_),
    .X(_0030_));
 sky130_fd_sc_hd__mux2_2 _1102_ (.A0(wdata[4]),
    .A1(\cal_r[2] [4]),
    .S(_0777_),
    .X(_0031_));
 sky130_fd_sc_hd__mux2_2 _1103_ (.A0(wdata[3]),
    .A1(\cal_r[2] [3]),
    .S(_0777_),
    .X(_0032_));
 sky130_fd_sc_hd__mux2_2 _1104_ (.A0(wdata[2]),
    .A1(\cal_r[2] [2]),
    .S(_0777_),
    .X(_0033_));
 sky130_fd_sc_hd__mux2_2 _1105_ (.A0(wdata[1]),
    .A1(\cal_r[2] [1]),
    .S(_0777_),
    .X(_0034_));
 sky130_fd_sc_hd__mux2_2 _1106_ (.A0(wdata[0]),
    .A1(\cal_r[2] [0]),
    .S(_0777_),
    .X(_0035_));
 sky130_fd_sc_hd__o21ai_4 _1107_ (.A1(start_pending),
    .A2(gate_en),
    .B1(_0763_),
    .Y(_0780_));
 sky130_fd_sc_hd__nand2_1 _1109_ (.A(gate_cnt[30]),
    .B(_0780_),
    .Y(_0782_));
 sky130_fd_sc_hd__inv_1 _1111_ (.A(gate_cnt[16]),
    .Y(_0293_));
 sky130_fd_sc_hd__inv_1 _1112_ (.A(gate_cnt[17]),
    .Y(_0294_));
 sky130_fd_sc_hd__nand3_2 _1113_ (.A(gate_cnt[4]),
    .B(gate_cnt[2]),
    .C(gate_cnt[3]),
    .Y(_0295_));
 sky130_fd_sc_hd__nand3_1 _1114_ (.A(gate_cnt[7]),
    .B(gate_cnt[8]),
    .C(gate_cnt[12]),
    .Y(_0296_));
 sky130_fd_sc_hd__nand3_1 _1115_ (.A(gate_cnt[6]),
    .B(gate_cnt[0]),
    .C(gate_cnt[9]),
    .Y(_0297_));
 sky130_fd_sc_hd__nand4_1 _1116_ (.A(gate_cnt[1]),
    .B(gate_cnt[5]),
    .C(gate_cnt[10]),
    .D(gate_cnt[11]),
    .Y(_0298_));
 sky130_fd_sc_hd__nor4_4 _1117_ (.A(_0295_),
    .B(_0296_),
    .C(_0297_),
    .D(_0298_),
    .Y(_0299_));
 sky130_fd_sc_hd__nand4_1 _1118_ (.A(gate_cnt[13]),
    .B(gate_cnt[14]),
    .C(gate_cnt[15]),
    .D(_0299_),
    .Y(_0300_));
 sky130_fd_sc_hd__nor3_2 _1119_ (.A(_0293_),
    .B(_0294_),
    .C(_0300_),
    .Y(_0301_));
 sky130_fd_sc_hd__and3_1 _1120_ (.A(gate_cnt[18]),
    .B(gate_cnt[19]),
    .C(_0301_),
    .X(_0302_));
 sky130_fd_sc_hd__and4_4 _1121_ (.A(gate_cnt[20]),
    .B(gate_cnt[21]),
    .C(gate_cnt[22]),
    .D(_0302_),
    .X(_0303_));
 sky130_fd_sc_hd__and4_4 _1122_ (.A(gate_cnt[23]),
    .B(gate_cnt[24]),
    .C(gate_cnt[25]),
    .D(_0303_),
    .X(_0304_));
 sky130_fd_sc_hd__and4_4 _1123_ (.A(gate_cnt[26]),
    .B(gate_cnt[27]),
    .C(gate_cnt[28]),
    .D(_0304_),
    .X(_0305_));
 sky130_fd_sc_hd__nand2_1 _1124_ (.A(gate_en),
    .B(_0763_),
    .Y(_0306_));
 sky130_fd_sc_hd__or2_2 _1125_ (.A(start_pending),
    .B(_0306_),
    .X(_0307_));
 sky130_fd_sc_hd__a31o_2 _1126_ (.A1(gate_cnt[29]),
    .A2(gate_cnt[30]),
    .A3(_0305_),
    .B1(_0307_),
    .X(_0308_));
 sky130_fd_sc_hd__a21oi_1 _1127_ (.A1(gate_cnt[29]),
    .A2(_0305_),
    .B1(gate_cnt[30]),
    .Y(_0309_));
 sky130_fd_sc_hd__a21oi_1 _1128_ (.A1(_0782_),
    .A2(_0308_),
    .B1(_0309_),
    .Y(_0036_));
 sky130_fd_sc_hd__nand2_1 _1129_ (.A(gate_cnt[29]),
    .B(_0780_),
    .Y(_0310_));
 sky130_fd_sc_hd__a21o_1 _1130_ (.A1(gate_cnt[29]),
    .A2(_0305_),
    .B1(_0307_),
    .X(_0311_));
 sky130_fd_sc_hd__nor2_1 _1131_ (.A(gate_cnt[29]),
    .B(_0305_),
    .Y(_0312_));
 sky130_fd_sc_hd__a21oi_1 _1132_ (.A1(_0310_),
    .A2(_0311_),
    .B1(_0312_),
    .Y(_0037_));
 sky130_fd_sc_hd__o21ai_0 _1133_ (.A1(tog_s2),
    .A2(tog_s3),
    .B1(busy_r),
    .Y(_0313_));
 sky130_fd_sc_hd__a21oi_1 _1134_ (.A1(tog_s2),
    .A2(tog_s3),
    .B1(_0313_),
    .Y(_0314_));
 sky130_fd_sc_hd__nand3_1 _1135_ (.A(sel_q[2]),
    .B(_0770_),
    .C(_0314_),
    .Y(_0315_));
 sky130_fd_sc_hd__mux2_2 _1137_ (.A0(cnt_o[22]),
    .A1(\count_r[4] [22]),
    .S(_0315_),
    .X(_0038_));
 sky130_fd_sc_hd__mux2_2 _1138_ (.A0(cnt_o[21]),
    .A1(\count_r[4] [21]),
    .S(_0315_),
    .X(_0039_));
 sky130_fd_sc_hd__mux2_2 _1139_ (.A0(cnt_o[20]),
    .A1(\count_r[4] [20]),
    .S(_0315_),
    .X(_0040_));
 sky130_fd_sc_hd__mux2_2 _1140_ (.A0(cnt_o[19]),
    .A1(\count_r[4] [19]),
    .S(_0315_),
    .X(_0041_));
 sky130_fd_sc_hd__mux2_2 _1141_ (.A0(cnt_o[18]),
    .A1(\count_r[4] [18]),
    .S(_0315_),
    .X(_0042_));
 sky130_fd_sc_hd__mux2_2 _1142_ (.A0(cnt_o[17]),
    .A1(\count_r[4] [17]),
    .S(_0315_),
    .X(_0043_));
 sky130_fd_sc_hd__mux2_2 _1143_ (.A0(cnt_o[16]),
    .A1(\count_r[4] [16]),
    .S(_0315_),
    .X(_0044_));
 sky130_fd_sc_hd__mux2_2 _1144_ (.A0(cnt_o[15]),
    .A1(\count_r[4] [15]),
    .S(_0315_),
    .X(_0045_));
 sky130_fd_sc_hd__mux2_2 _1145_ (.A0(cnt_o[14]),
    .A1(\count_r[4] [14]),
    .S(_0315_),
    .X(_0046_));
 sky130_fd_sc_hd__mux2_2 _1146_ (.A0(cnt_o[13]),
    .A1(\count_r[4] [13]),
    .S(_0315_),
    .X(_0047_));
 sky130_fd_sc_hd__mux2_2 _1148_ (.A0(cnt_o[12]),
    .A1(\count_r[4] [12]),
    .S(_0315_),
    .X(_0048_));
 sky130_fd_sc_hd__mux2_2 _1149_ (.A0(cnt_o[11]),
    .A1(\count_r[4] [11]),
    .S(_0315_),
    .X(_0049_));
 sky130_fd_sc_hd__mux2_2 _1150_ (.A0(cnt_o[10]),
    .A1(\count_r[4] [10]),
    .S(_0315_),
    .X(_0050_));
 sky130_fd_sc_hd__mux2_2 _1151_ (.A0(cnt_o[9]),
    .A1(\count_r[4] [9]),
    .S(_0315_),
    .X(_0051_));
 sky130_fd_sc_hd__mux2_2 _1152_ (.A0(cnt_o[8]),
    .A1(\count_r[4] [8]),
    .S(_0315_),
    .X(_0052_));
 sky130_fd_sc_hd__mux2_2 _1153_ (.A0(cnt_o[7]),
    .A1(\count_r[4] [7]),
    .S(_0315_),
    .X(_0053_));
 sky130_fd_sc_hd__mux2_2 _1154_ (.A0(cnt_o[6]),
    .A1(\count_r[4] [6]),
    .S(_0315_),
    .X(_0054_));
 sky130_fd_sc_hd__mux2_2 _1155_ (.A0(cnt_o[5]),
    .A1(\count_r[4] [5]),
    .S(_0315_),
    .X(_0055_));
 sky130_fd_sc_hd__mux2_2 _1156_ (.A0(cnt_o[4]),
    .A1(\count_r[4] [4]),
    .S(_0315_),
    .X(_0056_));
 sky130_fd_sc_hd__mux2_2 _1157_ (.A0(cnt_o[3]),
    .A1(\count_r[4] [3]),
    .S(_0315_),
    .X(_0057_));
 sky130_fd_sc_hd__mux2_2 _1158_ (.A0(cnt_o[2]),
    .A1(\count_r[4] [2]),
    .S(_0315_),
    .X(_0058_));
 sky130_fd_sc_hd__mux2_2 _1159_ (.A0(cnt_o[1]),
    .A1(\count_r[4] [1]),
    .S(_0315_),
    .X(_0059_));
 sky130_fd_sc_hd__mux2_2 _1160_ (.A0(cnt_o[0]),
    .A1(\count_r[4] [0]),
    .S(_0315_),
    .X(_0060_));
 sky130_fd_sc_hd__nand2_1 _1161_ (.A(_0771_),
    .B(_0314_),
    .Y(_0318_));
 sky130_fd_sc_hd__mux2_2 _1163_ (.A0(cnt_o[22]),
    .A1(\count_r[2] [22]),
    .S(_0318_),
    .X(_0061_));
 sky130_fd_sc_hd__mux2_2 _1164_ (.A0(cnt_o[21]),
    .A1(\count_r[2] [21]),
    .S(_0318_),
    .X(_0062_));
 sky130_fd_sc_hd__mux2_2 _1165_ (.A0(cnt_o[20]),
    .A1(\count_r[2] [20]),
    .S(_0318_),
    .X(_0063_));
 sky130_fd_sc_hd__mux2_2 _1166_ (.A0(cnt_o[19]),
    .A1(\count_r[2] [19]),
    .S(_0318_),
    .X(_0064_));
 sky130_fd_sc_hd__mux2_2 _1167_ (.A0(cnt_o[18]),
    .A1(\count_r[2] [18]),
    .S(_0318_),
    .X(_0065_));
 sky130_fd_sc_hd__mux2_2 _1168_ (.A0(cnt_o[17]),
    .A1(\count_r[2] [17]),
    .S(_0318_),
    .X(_0066_));
 sky130_fd_sc_hd__mux2_2 _1169_ (.A0(cnt_o[16]),
    .A1(\count_r[2] [16]),
    .S(_0318_),
    .X(_0067_));
 sky130_fd_sc_hd__mux2_2 _1170_ (.A0(cnt_o[15]),
    .A1(\count_r[2] [15]),
    .S(_0318_),
    .X(_0068_));
 sky130_fd_sc_hd__mux2_2 _1171_ (.A0(cnt_o[14]),
    .A1(\count_r[2] [14]),
    .S(_0318_),
    .X(_0069_));
 sky130_fd_sc_hd__mux2_2 _1172_ (.A0(cnt_o[13]),
    .A1(\count_r[2] [13]),
    .S(_0318_),
    .X(_0070_));
 sky130_fd_sc_hd__mux2_2 _1174_ (.A0(cnt_o[12]),
    .A1(\count_r[2] [12]),
    .S(_0318_),
    .X(_0071_));
 sky130_fd_sc_hd__mux2_2 _1175_ (.A0(cnt_o[11]),
    .A1(\count_r[2] [11]),
    .S(_0318_),
    .X(_0072_));
 sky130_fd_sc_hd__mux2_2 _1176_ (.A0(cnt_o[10]),
    .A1(\count_r[2] [10]),
    .S(_0318_),
    .X(_0073_));
 sky130_fd_sc_hd__mux2_2 _1177_ (.A0(cnt_o[9]),
    .A1(\count_r[2] [9]),
    .S(_0318_),
    .X(_0074_));
 sky130_fd_sc_hd__mux2_2 _1178_ (.A0(cnt_o[8]),
    .A1(\count_r[2] [8]),
    .S(_0318_),
    .X(_0075_));
 sky130_fd_sc_hd__mux2_2 _1179_ (.A0(cnt_o[7]),
    .A1(\count_r[2] [7]),
    .S(_0318_),
    .X(_0076_));
 sky130_fd_sc_hd__mux2_2 _1180_ (.A0(cnt_o[6]),
    .A1(\count_r[2] [6]),
    .S(_0318_),
    .X(_0077_));
 sky130_fd_sc_hd__mux2_2 _1181_ (.A0(cnt_o[5]),
    .A1(\count_r[2] [5]),
    .S(_0318_),
    .X(_0078_));
 sky130_fd_sc_hd__mux2_2 _1182_ (.A0(cnt_o[4]),
    .A1(\count_r[2] [4]),
    .S(_0318_),
    .X(_0079_));
 sky130_fd_sc_hd__mux2_2 _1183_ (.A0(cnt_o[3]),
    .A1(\count_r[2] [3]),
    .S(_0318_),
    .X(_0080_));
 sky130_fd_sc_hd__mux2_2 _1184_ (.A0(cnt_o[2]),
    .A1(\count_r[2] [2]),
    .S(_0318_),
    .X(_0081_));
 sky130_fd_sc_hd__mux2_2 _1185_ (.A0(cnt_o[1]),
    .A1(\count_r[2] [1]),
    .S(_0318_),
    .X(_0082_));
 sky130_fd_sc_hd__mux2_2 _1186_ (.A0(cnt_o[0]),
    .A1(\count_r[2] [0]),
    .S(_0318_),
    .X(_0083_));
 sky130_fd_sc_hd__inv_1 _1187_ (.A(gate_cnt[28]),
    .Y(_0321_));
 sky130_fd_sc_hd__nand3_1 _1188_ (.A(gate_cnt[26]),
    .B(gate_cnt[27]),
    .C(_0304_),
    .Y(_0322_));
 sky130_fd_sc_hd__a2bb2oi_1 _1189_ (.A1_N(_0305_),
    .A2_N(_0307_),
    .B1(gate_cnt[28]),
    .B2(_0780_),
    .Y(_0323_));
 sky130_fd_sc_hd__a21oi_1 _1190_ (.A1(_0321_),
    .A2(_0322_),
    .B1(_0323_),
    .Y(_0084_));
 sky130_fd_sc_hd__inv_1 _1191_ (.A(gate_cnt[27]),
    .Y(_0324_));
 sky130_fd_sc_hd__nand2_1 _1192_ (.A(start_pending),
    .B(_0763_),
    .Y(_0325_));
 sky130_fd_sc_hd__nand2_1 _1193_ (.A(_0325_),
    .B(_0306_),
    .Y(_0326_));
 sky130_fd_sc_hd__nor2_1 _1194_ (.A(start_pending),
    .B(_0306_),
    .Y(_0327_));
 sky130_fd_sc_hd__inv_1 _1195_ (.A(gate_cnt[25]),
    .Y(_0328_));
 sky130_fd_sc_hd__inv_1 _1196_ (.A(gate_cnt[26]),
    .Y(_0329_));
 sky130_fd_sc_hd__nand2_1 _1197_ (.A(gate_cnt[2]),
    .B(gate_cnt[3]),
    .Y(_0330_));
 sky130_fd_sc_hd__nand4_1 _1198_ (.A(gate_cnt[6]),
    .B(gate_cnt[4]),
    .C(gate_cnt[1]),
    .D(gate_cnt[0]),
    .Y(_0331_));
 sky130_fd_sc_hd__nand3_1 _1199_ (.A(gate_cnt[10]),
    .B(gate_cnt[11]),
    .C(gate_cnt[12]),
    .Y(_0332_));
 sky130_fd_sc_hd__nand4_1 _1200_ (.A(gate_cnt[5]),
    .B(gate_cnt[7]),
    .C(gate_cnt[8]),
    .D(gate_cnt[9]),
    .Y(_0333_));
 sky130_fd_sc_hd__nor4_1 _1201_ (.A(_0330_),
    .B(_0331_),
    .C(_0332_),
    .D(_0333_),
    .Y(_0334_));
 sky130_fd_sc_hd__and4_1 _1202_ (.A(gate_cnt[13]),
    .B(gate_cnt[14]),
    .C(gate_cnt[15]),
    .D(_0334_),
    .X(_0335_));
 sky130_fd_sc_hd__and4_1 _1203_ (.A(gate_cnt[16]),
    .B(gate_cnt[17]),
    .C(gate_cnt[18]),
    .D(_0335_),
    .X(_0336_));
 sky130_fd_sc_hd__and4_1 _1204_ (.A(gate_cnt[19]),
    .B(gate_cnt[20]),
    .C(gate_cnt[21]),
    .D(_0336_),
    .X(_0337_));
 sky130_fd_sc_hd__nand4_1 _1205_ (.A(gate_cnt[22]),
    .B(gate_cnt[23]),
    .C(gate_cnt[24]),
    .D(_0337_),
    .Y(_0338_));
 sky130_fd_sc_hd__o31ai_1 _1206_ (.A1(_0328_),
    .A2(_0329_),
    .A3(_0338_),
    .B1(_0324_),
    .Y(_0339_));
 sky130_fd_sc_hd__nand3_1 _1207_ (.A(_0322_),
    .B(_0327_),
    .C(_0339_),
    .Y(_0340_));
 sky130_fd_sc_hd__o21ai_0 _1208_ (.A1(_0324_),
    .A2(_0326_),
    .B1(_0340_),
    .Y(_0085_));
 sky130_fd_sc_hd__xnor2_1 _1210_ (.A(gate_cnt[26]),
    .B(_0304_),
    .Y(_0342_));
 sky130_fd_sc_hd__o22ai_1 _1211_ (.A1(_0329_),
    .A2(_0326_),
    .B1(_0307_),
    .B2(_0342_),
    .Y(_0086_));
 sky130_fd_sc_hd__nor2_1 _1212_ (.A(_0304_),
    .B(_0307_),
    .Y(_0343_));
 sky130_fd_sc_hd__a21oi_1 _1213_ (.A1(gate_cnt[25]),
    .A2(_0780_),
    .B1(_0343_),
    .Y(_0344_));
 sky130_fd_sc_hd__a21oi_1 _1214_ (.A1(_0328_),
    .A2(_0338_),
    .B1(_0344_),
    .Y(_0087_));
 sky130_fd_sc_hd__a21oi_1 _1215_ (.A1(gate_cnt[23]),
    .A2(_0303_),
    .B1(gate_cnt[24]),
    .Y(_0345_));
 sky130_fd_sc_hd__nand2_1 _1216_ (.A(_0338_),
    .B(_0327_),
    .Y(_0346_));
 sky130_fd_sc_hd__nand2_1 _1217_ (.A(gate_cnt[24]),
    .B(_0780_),
    .Y(_0347_));
 sky130_fd_sc_hd__o21ai_0 _1218_ (.A1(_0345_),
    .A2(_0346_),
    .B1(_0347_),
    .Y(_0088_));
 sky130_fd_sc_hd__nand2_1 _1219_ (.A(gate_cnt[23]),
    .B(_0780_),
    .Y(_0348_));
 sky130_fd_sc_hd__a21oi_1 _1220_ (.A1(gate_cnt[23]),
    .A2(_0303_),
    .B1(_0307_),
    .Y(_0349_));
 sky130_fd_sc_hd__o21ai_0 _1221_ (.A1(gate_cnt[23]),
    .A2(_0303_),
    .B1(_0349_),
    .Y(_0350_));
 sky130_fd_sc_hd__nand2_1 _1222_ (.A(_0348_),
    .B(_0350_),
    .Y(_0089_));
 sky130_fd_sc_hd__nor2_1 _1223_ (.A(gate_cnt[22]),
    .B(_0337_),
    .Y(_0351_));
 sky130_fd_sc_hd__nand2_1 _1224_ (.A(gate_cnt[22]),
    .B(_0780_),
    .Y(_0352_));
 sky130_fd_sc_hd__o31ai_1 _1225_ (.A1(_0303_),
    .A2(_0307_),
    .A3(_0351_),
    .B1(_0352_),
    .Y(_0090_));
 sky130_fd_sc_hd__nand2_1 _1226_ (.A(gate_cnt[20]),
    .B(_0302_),
    .Y(_0353_));
 sky130_fd_sc_hd__xor2_1 _1227_ (.A(gate_cnt[21]),
    .B(_0353_),
    .X(_0354_));
 sky130_fd_sc_hd__nand2_1 _1228_ (.A(gate_cnt[21]),
    .B(_0780_),
    .Y(_0355_));
 sky130_fd_sc_hd__o21ai_0 _1229_ (.A1(_0307_),
    .A2(_0354_),
    .B1(_0355_),
    .Y(_0091_));
 sky130_fd_sc_hd__nor2_1 _1230_ (.A(gate_cnt[20]),
    .B(_0302_),
    .Y(_0356_));
 sky130_fd_sc_hd__a22oi_1 _1231_ (.A1(gate_cnt[20]),
    .A2(_0780_),
    .B1(_0353_),
    .B2(_0327_),
    .Y(_0357_));
 sky130_fd_sc_hd__nor2_1 _1232_ (.A(_0356_),
    .B(_0357_),
    .Y(_0092_));
 sky130_fd_sc_hd__nor2_1 _1233_ (.A(gate_cnt[19]),
    .B(_0336_),
    .Y(_0358_));
 sky130_fd_sc_hd__nand2_1 _1234_ (.A(gate_cnt[19]),
    .B(_0780_),
    .Y(_0359_));
 sky130_fd_sc_hd__o31ai_1 _1235_ (.A1(_0302_),
    .A2(_0307_),
    .A3(_0358_),
    .B1(_0359_),
    .Y(_0093_));
 sky130_fd_sc_hd__nor2_1 _1236_ (.A(gate_cnt[18]),
    .B(_0301_),
    .Y(_0360_));
 sky130_fd_sc_hd__nand2_1 _1237_ (.A(gate_cnt[18]),
    .B(_0780_),
    .Y(_0361_));
 sky130_fd_sc_hd__o31ai_1 _1238_ (.A1(_0336_),
    .A2(_0307_),
    .A3(_0360_),
    .B1(_0361_),
    .Y(_0094_));
 sky130_fd_sc_hd__a21oi_1 _1239_ (.A1(gate_cnt[16]),
    .A2(_0335_),
    .B1(gate_cnt[17]),
    .Y(_0362_));
 sky130_fd_sc_hd__nand2_1 _1240_ (.A(gate_cnt[17]),
    .B(_0780_),
    .Y(_0363_));
 sky130_fd_sc_hd__o31ai_1 _1241_ (.A1(_0301_),
    .A2(_0307_),
    .A3(_0362_),
    .B1(_0363_),
    .Y(_0095_));
 sky130_fd_sc_hd__xnor2_1 _1242_ (.A(_0293_),
    .B(_0300_),
    .Y(_0364_));
 sky130_fd_sc_hd__o22ai_1 _1243_ (.A1(_0293_),
    .A2(_0326_),
    .B1(_0307_),
    .B2(_0364_),
    .Y(_0096_));
 sky130_fd_sc_hd__nand3_1 _1244_ (.A(gate_cnt[13]),
    .B(gate_cnt[14]),
    .C(_0299_),
    .Y(_0365_));
 sky130_fd_sc_hd__xor2_1 _1245_ (.A(gate_cnt[15]),
    .B(_0365_),
    .X(_0366_));
 sky130_fd_sc_hd__nand2_1 _1246_ (.A(gate_cnt[15]),
    .B(_0780_),
    .Y(_0367_));
 sky130_fd_sc_hd__o21ai_0 _1247_ (.A1(_0307_),
    .A2(_0366_),
    .B1(_0367_),
    .Y(_0097_));
 sky130_fd_sc_hd__a21o_1 _1248_ (.A1(gate_cnt[13]),
    .A2(_0299_),
    .B1(gate_cnt[14]),
    .X(_0368_));
 sky130_fd_sc_hd__a32o_1 _1249_ (.A1(_0365_),
    .A2(_0327_),
    .A3(_0368_),
    .B1(_0780_),
    .B2(gate_cnt[14]),
    .X(_0098_));
 sky130_fd_sc_hd__nand2_1 _1250_ (.A(_0299_),
    .B(_0327_),
    .Y(_0369_));
 sky130_fd_sc_hd__and2_0 _1251_ (.A(start_pending),
    .B(_0763_),
    .X(_0370_));
 sky130_fd_sc_hd__a31oi_1 _1252_ (.A1(gate_en),
    .A2(_0763_),
    .A3(_0299_),
    .B1(_0370_),
    .Y(_0371_));
 sky130_fd_sc_hd__nand2_1 _1253_ (.A(gate_cnt[13]),
    .B(_0371_),
    .Y(_0372_));
 sky130_fd_sc_hd__o21ai_0 _1254_ (.A1(gate_cnt[13]),
    .A2(_0369_),
    .B1(_0372_),
    .Y(_0099_));
 sky130_fd_sc_hd__nand2_1 _1255_ (.A(gate_cnt[1]),
    .B(gate_cnt[0]),
    .Y(_0373_));
 sky130_fd_sc_hd__nor3_1 _1256_ (.A(_0780_),
    .B(_0373_),
    .C(_0295_),
    .Y(_0374_));
 sky130_fd_sc_hd__and3_1 _1257_ (.A(gate_cnt[6]),
    .B(gate_cnt[5]),
    .C(_0374_),
    .X(_0375_));
 sky130_fd_sc_hd__and3_1 _1258_ (.A(gate_cnt[7]),
    .B(gate_cnt[8]),
    .C(_0375_),
    .X(_0376_));
 sky130_fd_sc_hd__and2_1 _1259_ (.A(gate_cnt[9]),
    .B(_0376_),
    .X(_0377_));
 sky130_fd_sc_hd__and3_1 _1260_ (.A(gate_cnt[10]),
    .B(gate_cnt[11]),
    .C(_0377_),
    .X(_0378_));
 sky130_fd_sc_hd__o21a_1 _1261_ (.A1(gate_cnt[12]),
    .A2(_0378_),
    .B1(_0371_),
    .X(_0100_));
 sky130_fd_sc_hd__a21oi_1 _1262_ (.A1(gate_cnt[10]),
    .A2(_0377_),
    .B1(gate_cnt[11]),
    .Y(_0379_));
 sky130_fd_sc_hd__nor3_1 _1263_ (.A(_0370_),
    .B(_0378_),
    .C(_0379_),
    .Y(_0101_));
 sky130_fd_sc_hd__o21ai_0 _1264_ (.A1(gate_cnt[10]),
    .A2(_0377_),
    .B1(_0325_),
    .Y(_0380_));
 sky130_fd_sc_hd__a21oi_1 _1265_ (.A1(gate_cnt[10]),
    .A2(_0377_),
    .B1(_0380_),
    .Y(_0102_));
 sky130_fd_sc_hd__o21ai_0 _1266_ (.A1(gate_cnt[9]),
    .A2(_0376_),
    .B1(_0325_),
    .Y(_0381_));
 sky130_fd_sc_hd__nor2_1 _1267_ (.A(_0377_),
    .B(_0381_),
    .Y(_0103_));
 sky130_fd_sc_hd__and2_1 _1268_ (.A(gate_cnt[7]),
    .B(_0375_),
    .X(_0382_));
 sky130_fd_sc_hd__o21ai_0 _1269_ (.A1(gate_cnt[8]),
    .A2(_0382_),
    .B1(_0325_),
    .Y(_0383_));
 sky130_fd_sc_hd__nor2_1 _1270_ (.A(_0376_),
    .B(_0383_),
    .Y(_0104_));
 sky130_fd_sc_hd__o21ai_0 _1271_ (.A1(gate_cnt[7]),
    .A2(_0375_),
    .B1(_0325_),
    .Y(_0384_));
 sky130_fd_sc_hd__nor2_1 _1272_ (.A(_0382_),
    .B(_0384_),
    .Y(_0105_));
 sky130_fd_sc_hd__a21oi_1 _1273_ (.A1(gate_cnt[5]),
    .A2(_0374_),
    .B1(gate_cnt[6]),
    .Y(_0385_));
 sky130_fd_sc_hd__nor3_1 _1274_ (.A(_0370_),
    .B(_0375_),
    .C(_0385_),
    .Y(_0106_));
 sky130_fd_sc_hd__o21ai_0 _1275_ (.A1(gate_cnt[5]),
    .A2(_0374_),
    .B1(_0325_),
    .Y(_0386_));
 sky130_fd_sc_hd__a21oi_1 _1276_ (.A1(gate_cnt[5]),
    .A2(_0374_),
    .B1(_0386_),
    .Y(_0107_));
 sky130_fd_sc_hd__nor3_1 _1277_ (.A(_0780_),
    .B(_0330_),
    .C(_0373_),
    .Y(_0387_));
 sky130_fd_sc_hd__o21ai_0 _1278_ (.A1(gate_cnt[4]),
    .A2(_0387_),
    .B1(_0325_),
    .Y(_0388_));
 sky130_fd_sc_hd__nor2_1 _1279_ (.A(_0374_),
    .B(_0388_),
    .Y(_0108_));
 sky130_fd_sc_hd__nor2_1 _1280_ (.A(_0780_),
    .B(_0373_),
    .Y(_0389_));
 sky130_fd_sc_hd__a21oi_1 _1281_ (.A1(gate_cnt[2]),
    .A2(_0389_),
    .B1(gate_cnt[3]),
    .Y(_0390_));
 sky130_fd_sc_hd__nor3_1 _1282_ (.A(_0370_),
    .B(_0387_),
    .C(_0390_),
    .Y(_0109_));
 sky130_fd_sc_hd__o21ai_0 _1283_ (.A1(gate_cnt[2]),
    .A2(_0389_),
    .B1(_0325_),
    .Y(_0391_));
 sky130_fd_sc_hd__a21oi_1 _1284_ (.A1(gate_cnt[2]),
    .A2(_0389_),
    .B1(_0391_),
    .Y(_0110_));
 sky130_fd_sc_hd__a21oi_1 _1285_ (.A1(gate_cnt[0]),
    .A2(_0326_),
    .B1(gate_cnt[1]),
    .Y(_0392_));
 sky130_fd_sc_hd__nor3_1 _1286_ (.A(_0370_),
    .B(_0389_),
    .C(_0392_),
    .Y(_0111_));
 sky130_fd_sc_hd__nor2_1 _1287_ (.A(gate_cnt[0]),
    .B(_0327_),
    .Y(_0393_));
 sky130_fd_sc_hd__a21oi_1 _1288_ (.A1(gate_cnt[0]),
    .A2(_0326_),
    .B1(_0393_),
    .Y(_0112_));
 sky130_fd_sc_hd__nand4b_1 _1289_ (.A_N(sel_q[2]),
    .B(_0314_),
    .C(sel_q[0]),
    .D(sel_q[1]),
    .Y(_0394_));
 sky130_fd_sc_hd__mux2_2 _1291_ (.A0(cnt_o[22]),
    .A1(\count_r[3] [22]),
    .S(net8),
    .X(_0113_));
 sky130_fd_sc_hd__mux2_2 _1292_ (.A0(cnt_o[21]),
    .A1(\count_r[3] [21]),
    .S(net8),
    .X(_0114_));
 sky130_fd_sc_hd__mux2_2 _1293_ (.A0(cnt_o[20]),
    .A1(\count_r[3] [20]),
    .S(net8),
    .X(_0115_));
 sky130_fd_sc_hd__mux2_2 _1294_ (.A0(cnt_o[19]),
    .A1(\count_r[3] [19]),
    .S(net8),
    .X(_0116_));
 sky130_fd_sc_hd__mux2_2 _1295_ (.A0(cnt_o[18]),
    .A1(\count_r[3] [18]),
    .S(net8),
    .X(_0117_));
 sky130_fd_sc_hd__mux2_2 _1296_ (.A0(cnt_o[17]),
    .A1(\count_r[3] [17]),
    .S(net8),
    .X(_0118_));
 sky130_fd_sc_hd__mux2_2 _1297_ (.A0(cnt_o[16]),
    .A1(\count_r[3] [16]),
    .S(net8),
    .X(_0119_));
 sky130_fd_sc_hd__mux2_2 _1298_ (.A0(cnt_o[15]),
    .A1(\count_r[3] [15]),
    .S(net8),
    .X(_0120_));
 sky130_fd_sc_hd__mux2_2 _1299_ (.A0(cnt_o[14]),
    .A1(\count_r[3] [14]),
    .S(net8),
    .X(_0121_));
 sky130_fd_sc_hd__mux2_2 _1300_ (.A0(cnt_o[13]),
    .A1(\count_r[3] [13]),
    .S(net8),
    .X(_0122_));
 sky130_fd_sc_hd__mux2_2 _1302_ (.A0(cnt_o[12]),
    .A1(\count_r[3] [12]),
    .S(net8),
    .X(_0123_));
 sky130_fd_sc_hd__mux2_2 _1303_ (.A0(cnt_o[11]),
    .A1(\count_r[3] [11]),
    .S(net8),
    .X(_0124_));
 sky130_fd_sc_hd__mux2_2 _1304_ (.A0(cnt_o[10]),
    .A1(\count_r[3] [10]),
    .S(net8),
    .X(_0125_));
 sky130_fd_sc_hd__mux2_2 _1305_ (.A0(cnt_o[9]),
    .A1(\count_r[3] [9]),
    .S(net8),
    .X(_0126_));
 sky130_fd_sc_hd__mux2_2 _1306_ (.A0(cnt_o[8]),
    .A1(\count_r[3] [8]),
    .S(net8),
    .X(_0127_));
 sky130_fd_sc_hd__mux2_2 _1307_ (.A0(cnt_o[7]),
    .A1(\count_r[3] [7]),
    .S(net8),
    .X(_0128_));
 sky130_fd_sc_hd__mux2_2 _1308_ (.A0(cnt_o[6]),
    .A1(\count_r[3] [6]),
    .S(net8),
    .X(_0129_));
 sky130_fd_sc_hd__mux2_2 _1309_ (.A0(cnt_o[5]),
    .A1(\count_r[3] [5]),
    .S(net8),
    .X(_0130_));
 sky130_fd_sc_hd__mux2_2 _1310_ (.A0(cnt_o[4]),
    .A1(\count_r[3] [4]),
    .S(net8),
    .X(_0131_));
 sky130_fd_sc_hd__mux2_2 _1311_ (.A0(cnt_o[3]),
    .A1(\count_r[3] [3]),
    .S(net8),
    .X(_0132_));
 sky130_fd_sc_hd__mux2_2 _1312_ (.A0(cnt_o[2]),
    .A1(\count_r[3] [2]),
    .S(net8),
    .X(_0133_));
 sky130_fd_sc_hd__mux2_2 _1313_ (.A0(cnt_o[1]),
    .A1(\count_r[3] [1]),
    .S(net8),
    .X(_0134_));
 sky130_fd_sc_hd__mux2_2 _1314_ (.A0(cnt_o[0]),
    .A1(\count_r[3] [0]),
    .S(net8),
    .X(_0135_));
 sky130_fd_sc_hd__nand3_1 _1315_ (.A(_0760_),
    .B(_0773_),
    .C(net14),
    .Y(_0397_));
 sky130_fd_sc_hd__mux2_2 _1317_ (.A0(wdata[22]),
    .A1(\cal_r[1] [22]),
    .S(_0397_),
    .X(_0136_));
 sky130_fd_sc_hd__mux2_2 _1318_ (.A0(wdata[21]),
    .A1(\cal_r[1] [21]),
    .S(_0397_),
    .X(_0137_));
 sky130_fd_sc_hd__mux2_2 _1319_ (.A0(wdata[20]),
    .A1(\cal_r[1] [20]),
    .S(_0397_),
    .X(_0138_));
 sky130_fd_sc_hd__mux2_2 _1320_ (.A0(wdata[19]),
    .A1(\cal_r[1] [19]),
    .S(_0397_),
    .X(_0139_));
 sky130_fd_sc_hd__mux2_2 _1321_ (.A0(wdata[18]),
    .A1(\cal_r[1] [18]),
    .S(_0397_),
    .X(_0140_));
 sky130_fd_sc_hd__mux2_2 _1322_ (.A0(wdata[17]),
    .A1(\cal_r[1] [17]),
    .S(_0397_),
    .X(_0141_));
 sky130_fd_sc_hd__mux2_2 _1323_ (.A0(wdata[16]),
    .A1(\cal_r[1] [16]),
    .S(_0397_),
    .X(_0142_));
 sky130_fd_sc_hd__mux2_2 _1324_ (.A0(wdata[15]),
    .A1(\cal_r[1] [15]),
    .S(_0397_),
    .X(_0143_));
 sky130_fd_sc_hd__mux2_2 _1325_ (.A0(wdata[14]),
    .A1(\cal_r[1] [14]),
    .S(_0397_),
    .X(_0144_));
 sky130_fd_sc_hd__mux2_2 _1326_ (.A0(wdata[13]),
    .A1(\cal_r[1] [13]),
    .S(_0397_),
    .X(_0145_));
 sky130_fd_sc_hd__mux2_2 _1328_ (.A0(wdata[12]),
    .A1(\cal_r[1] [12]),
    .S(_0397_),
    .X(_0146_));
 sky130_fd_sc_hd__mux2_2 _1329_ (.A0(wdata[11]),
    .A1(\cal_r[1] [11]),
    .S(_0397_),
    .X(_0147_));
 sky130_fd_sc_hd__mux2_2 _1330_ (.A0(wdata[10]),
    .A1(\cal_r[1] [10]),
    .S(_0397_),
    .X(_0148_));
 sky130_fd_sc_hd__mux2_2 _1331_ (.A0(wdata[9]),
    .A1(\cal_r[1] [9]),
    .S(_0397_),
    .X(_0149_));
 sky130_fd_sc_hd__mux2_2 _1332_ (.A0(wdata[8]),
    .A1(\cal_r[1] [8]),
    .S(_0397_),
    .X(_0150_));
 sky130_fd_sc_hd__mux2_2 _1333_ (.A0(wdata[7]),
    .A1(\cal_r[1] [7]),
    .S(_0397_),
    .X(_0151_));
 sky130_fd_sc_hd__mux2_2 _1334_ (.A0(wdata[6]),
    .A1(\cal_r[1] [6]),
    .S(_0397_),
    .X(_0152_));
 sky130_fd_sc_hd__mux2_2 _1335_ (.A0(wdata[5]),
    .A1(\cal_r[1] [5]),
    .S(_0397_),
    .X(_0153_));
 sky130_fd_sc_hd__mux2_2 _1336_ (.A0(wdata[4]),
    .A1(\cal_r[1] [4]),
    .S(_0397_),
    .X(_0154_));
 sky130_fd_sc_hd__mux2_2 _1337_ (.A0(wdata[3]),
    .A1(\cal_r[1] [3]),
    .S(_0397_),
    .X(_0155_));
 sky130_fd_sc_hd__mux2_2 _1338_ (.A0(wdata[2]),
    .A1(\cal_r[1] [2]),
    .S(_0397_),
    .X(_0156_));
 sky130_fd_sc_hd__mux2_2 _1339_ (.A0(wdata[1]),
    .A1(\cal_r[1] [1]),
    .S(_0397_),
    .X(_0157_));
 sky130_fd_sc_hd__mux2_2 _1340_ (.A0(wdata[0]),
    .A1(\cal_r[1] [0]),
    .S(_0397_),
    .X(_0158_));
 sky130_fd_sc_hd__nand2_1 _1341_ (.A(_0760_),
    .B(_0679_),
    .Y(_0400_));
 sky130_fd_sc_hd__mux2_2 _1342_ (.A0(wdata[7]),
    .A1(ctrl_k[3]),
    .S(_0400_),
    .X(_0159_));
 sky130_fd_sc_hd__mux2_2 _1343_ (.A0(wdata[6]),
    .A1(ctrl_k[2]),
    .S(_0400_),
    .X(_0160_));
 sky130_fd_sc_hd__mux2_2 _1344_ (.A0(wdata[5]),
    .A1(ctrl_k[1]),
    .S(_0400_),
    .X(_0161_));
 sky130_fd_sc_hd__mux2_2 _1345_ (.A0(wdata[4]),
    .A1(ctrl_k[0]),
    .S(_0400_),
    .X(_0162_));
 sky130_fd_sc_hd__nand2_1 _1346_ (.A(_0768_),
    .B(_0314_),
    .Y(_0401_));
 sky130_fd_sc_hd__mux2_2 _1348_ (.A0(cnt_o[22]),
    .A1(\count_r[1] [22]),
    .S(_0401_),
    .X(_0163_));
 sky130_fd_sc_hd__mux2_2 _1349_ (.A0(cnt_o[21]),
    .A1(\count_r[1] [21]),
    .S(_0401_),
    .X(_0164_));
 sky130_fd_sc_hd__mux2_2 _1350_ (.A0(cnt_o[20]),
    .A1(\count_r[1] [20]),
    .S(_0401_),
    .X(_0165_));
 sky130_fd_sc_hd__mux2_2 _1351_ (.A0(cnt_o[19]),
    .A1(\count_r[1] [19]),
    .S(_0401_),
    .X(_0166_));
 sky130_fd_sc_hd__mux2_2 _1352_ (.A0(cnt_o[18]),
    .A1(\count_r[1] [18]),
    .S(_0401_),
    .X(_0167_));
 sky130_fd_sc_hd__mux2_2 _1353_ (.A0(cnt_o[17]),
    .A1(\count_r[1] [17]),
    .S(_0401_),
    .X(_0168_));
 sky130_fd_sc_hd__mux2_2 _1354_ (.A0(cnt_o[16]),
    .A1(\count_r[1] [16]),
    .S(_0401_),
    .X(_0169_));
 sky130_fd_sc_hd__mux2_2 _1355_ (.A0(cnt_o[15]),
    .A1(\count_r[1] [15]),
    .S(_0401_),
    .X(_0170_));
 sky130_fd_sc_hd__mux2_2 _1356_ (.A0(cnt_o[14]),
    .A1(\count_r[1] [14]),
    .S(_0401_),
    .X(_0171_));
 sky130_fd_sc_hd__mux2_2 _1357_ (.A0(cnt_o[13]),
    .A1(\count_r[1] [13]),
    .S(_0401_),
    .X(_0172_));
 sky130_fd_sc_hd__mux2_2 _1359_ (.A0(cnt_o[12]),
    .A1(\count_r[1] [12]),
    .S(_0401_),
    .X(_0173_));
 sky130_fd_sc_hd__mux2_2 _1360_ (.A0(cnt_o[11]),
    .A1(\count_r[1] [11]),
    .S(_0401_),
    .X(_0174_));
 sky130_fd_sc_hd__mux2_2 _1361_ (.A0(cnt_o[10]),
    .A1(\count_r[1] [10]),
    .S(_0401_),
    .X(_0175_));
 sky130_fd_sc_hd__mux2_2 _1362_ (.A0(cnt_o[9]),
    .A1(\count_r[1] [9]),
    .S(_0401_),
    .X(_0176_));
 sky130_fd_sc_hd__mux2_2 _1363_ (.A0(cnt_o[8]),
    .A1(\count_r[1] [8]),
    .S(_0401_),
    .X(_0177_));
 sky130_fd_sc_hd__mux2_2 _1364_ (.A0(cnt_o[7]),
    .A1(\count_r[1] [7]),
    .S(_0401_),
    .X(_0178_));
 sky130_fd_sc_hd__mux2_2 _1365_ (.A0(cnt_o[6]),
    .A1(\count_r[1] [6]),
    .S(_0401_),
    .X(_0179_));
 sky130_fd_sc_hd__mux2_2 _1366_ (.A0(cnt_o[5]),
    .A1(\count_r[1] [5]),
    .S(_0401_),
    .X(_0180_));
 sky130_fd_sc_hd__mux2_2 _1367_ (.A0(cnt_o[4]),
    .A1(\count_r[1] [4]),
    .S(_0401_),
    .X(_0181_));
 sky130_fd_sc_hd__mux2_2 _1368_ (.A0(cnt_o[3]),
    .A1(\count_r[1] [3]),
    .S(_0401_),
    .X(_0182_));
 sky130_fd_sc_hd__mux2_2 _1369_ (.A0(cnt_o[2]),
    .A1(\count_r[1] [2]),
    .S(_0401_),
    .X(_0183_));
 sky130_fd_sc_hd__mux2_2 _1370_ (.A0(cnt_o[1]),
    .A1(\count_r[1] [1]),
    .S(_0401_),
    .X(_0184_));
 sky130_fd_sc_hd__mux2_2 _1371_ (.A0(cnt_o[0]),
    .A1(\count_r[1] [0]),
    .S(_0401_),
    .X(_0185_));
 sky130_fd_sc_hd__nand2_1 _1372_ (.A(_0765_),
    .B(_0314_),
    .Y(_0404_));
 sky130_fd_sc_hd__mux2_2 _1374_ (.A0(cnt_o[22]),
    .A1(\count_r[0] [22]),
    .S(_0404_),
    .X(_0186_));
 sky130_fd_sc_hd__mux2_2 _1375_ (.A0(cnt_o[21]),
    .A1(\count_r[0] [21]),
    .S(_0404_),
    .X(_0187_));
 sky130_fd_sc_hd__mux2_2 _1376_ (.A0(cnt_o[20]),
    .A1(\count_r[0] [20]),
    .S(_0404_),
    .X(_0188_));
 sky130_fd_sc_hd__mux2_2 _1377_ (.A0(cnt_o[19]),
    .A1(\count_r[0] [19]),
    .S(_0404_),
    .X(_0189_));
 sky130_fd_sc_hd__mux2_2 _1378_ (.A0(cnt_o[18]),
    .A1(\count_r[0] [18]),
    .S(_0404_),
    .X(_0190_));
 sky130_fd_sc_hd__mux2_2 _1379_ (.A0(cnt_o[17]),
    .A1(\count_r[0] [17]),
    .S(_0404_),
    .X(_0191_));
 sky130_fd_sc_hd__mux2_2 _1380_ (.A0(cnt_o[16]),
    .A1(\count_r[0] [16]),
    .S(_0404_),
    .X(_0192_));
 sky130_fd_sc_hd__mux2_2 _1381_ (.A0(cnt_o[15]),
    .A1(\count_r[0] [15]),
    .S(_0404_),
    .X(_0193_));
 sky130_fd_sc_hd__mux2_2 _1382_ (.A0(cnt_o[14]),
    .A1(\count_r[0] [14]),
    .S(_0404_),
    .X(_0194_));
 sky130_fd_sc_hd__mux2_2 _1383_ (.A0(cnt_o[13]),
    .A1(\count_r[0] [13]),
    .S(_0404_),
    .X(_0195_));
 sky130_fd_sc_hd__mux2_2 _1385_ (.A0(cnt_o[12]),
    .A1(\count_r[0] [12]),
    .S(_0404_),
    .X(_0196_));
 sky130_fd_sc_hd__mux2_2 _1386_ (.A0(cnt_o[11]),
    .A1(\count_r[0] [11]),
    .S(_0404_),
    .X(_0197_));
 sky130_fd_sc_hd__mux2_2 _1387_ (.A0(cnt_o[10]),
    .A1(\count_r[0] [10]),
    .S(_0404_),
    .X(_0198_));
 sky130_fd_sc_hd__mux2_2 _1388_ (.A0(cnt_o[23]),
    .A1(\count_r[2] [23]),
    .S(_0318_),
    .X(_0199_));
 sky130_fd_sc_hd__mux2_2 _1389_ (.A0(cnt_o[23]),
    .A1(\count_r[4] [23]),
    .S(_0315_),
    .X(_0200_));
 sky130_fd_sc_hd__mux2_2 _1390_ (.A0(cnt_o[9]),
    .A1(\count_r[0] [9]),
    .S(_0404_),
    .X(_0201_));
 sky130_fd_sc_hd__mux2_2 _1391_ (.A0(wdata[23]),
    .A1(\cal_r[2] [23]),
    .S(_0777_),
    .X(_0202_));
 sky130_fd_sc_hd__mux2_2 _1392_ (.A0(wdata[23]),
    .A1(\cal_r[4] [23]),
    .S(_0774_),
    .X(_0203_));
 sky130_fd_sc_hd__mux2_2 _1393_ (.A0(wdata[3]),
    .A1(sel_q[2]),
    .S(_0763_),
    .X(_0204_));
 sky130_fd_sc_hd__mux2_2 _1394_ (.A0(wdata[3]),
    .A1(ctrl_sel[2]),
    .S(_0400_),
    .X(_0205_));
 sky130_fd_sc_hd__mux2_2 _1395_ (.A0(cnt_o[8]),
    .A1(\count_r[0] [8]),
    .S(_0404_),
    .X(_0206_));
 sky130_fd_sc_hd__mux2_2 _1398_ (.A0(wdata[8]),
    .A1(k_q[4]),
    .S(_0763_),
    .X(_0207_));
 sky130_fd_sc_hd__nand3_1 _1399_ (.A(_0760_),
    .B(net10),
    .C(_0773_),
    .Y(_0409_));
 sky130_fd_sc_hd__mux2_2 _1401_ (.A0(wdata[23]),
    .A1(\cal_r[3] [23]),
    .S(_0409_),
    .X(_0208_));
 sky130_fd_sc_hd__nor3_1 _1402_ (.A(_0520_),
    .B(_0518_),
    .C(_0519_),
    .Y(_0411_));
 sky130_fd_sc_hd__nand3_1 _1403_ (.A(_0760_),
    .B(_0773_),
    .C(_0411_),
    .Y(_0412_));
 sky130_fd_sc_hd__mux2_2 _1405_ (.A0(wdata[23]),
    .A1(\cal_r[0] [23]),
    .S(_0412_),
    .X(_0209_));
 sky130_fd_sc_hd__inv_1 _1406_ (.A(busy_r),
    .Y(_0414_));
 sky130_fd_sc_hd__o21ai_0 _1407_ (.A1(_0414_),
    .A2(_0314_),
    .B1(_0763_),
    .Y(_0210_));
 sky130_fd_sc_hd__mux2_2 _1408_ (.A0(cnt_o[23]),
    .A1(\count_r[0] [23]),
    .S(_0404_),
    .X(_0211_));
 sky130_fd_sc_hd__mux2_2 _1409_ (.A0(cnt_o[23]),
    .A1(\count_r[1] [23]),
    .S(_0401_),
    .X(_0212_));
 sky130_fd_sc_hd__a21o_1 _1410_ (.A1(done_r),
    .A2(_0763_),
    .B1(_0314_),
    .X(_0213_));
 sky130_fd_sc_hd__mux2_2 _1411_ (.A0(wdata[8]),
    .A1(ctrl_k[4]),
    .S(_0400_),
    .X(_0214_));
 sky130_fd_sc_hd__inv_1 _1412_ (.A(ovf_o),
    .Y(_0415_));
 sky130_fd_sc_hd__a21oi_1 _1413_ (.A1(ovf_r),
    .A2(_0763_),
    .B1(_0314_),
    .Y(_0416_));
 sky130_fd_sc_hd__a21oi_1 _1414_ (.A1(_0415_),
    .A2(_0314_),
    .B1(_0416_),
    .Y(_0215_));
 sky130_fd_sc_hd__mux2_2 _1415_ (.A0(wdata[23]),
    .A1(\cal_r[1] [23]),
    .S(_0397_),
    .X(_0216_));
 sky130_fd_sc_hd__mux2_2 _1416_ (.A0(cnt_o[23]),
    .A1(\count_r[3] [23]),
    .S(net8),
    .X(_0217_));
 sky130_fd_sc_hd__mux2_2 _1417_ (.A0(cnt_o[7]),
    .A1(\count_r[0] [7]),
    .S(_0404_),
    .X(_0218_));
 sky130_fd_sc_hd__or2_2 _1419_ (.A(k_q[0]),
    .B(k_q[1]),
    .X(_0418_));
 sky130_fd_sc_hd__a21oi_1 _1422_ (.A1(k_q[3]),
    .A2(k_q[2]),
    .B1(k_q[4]),
    .Y(_0421_));
 sky130_fd_sc_hd__a21boi_0 _1423_ (.A1(k_q[3]),
    .A2(_0418_),
    .B1_N(_0421_),
    .Y(_0422_));
 sky130_fd_sc_hd__or2_2 _1425_ (.A(k_q[3]),
    .B(k_q[4]),
    .X(_0424_));
 sky130_fd_sc_hd__o31ai_1 _1427_ (.A1(k_q[2]),
    .A2(k_q[1]),
    .A3(k_q[4]),
    .B1(_0424_),
    .Y(_0426_));
 sky130_fd_sc_hd__nand2b_1 _1428_ (.A_N(k_q[0]),
    .B(k_q[1]),
    .Y(_0427_));
 sky130_fd_sc_hd__nor3b_1 _1429_ (.A(k_q[2]),
    .B(_0427_),
    .C_N(k_q[3]),
    .Y(_0428_));
 sky130_fd_sc_hd__nor2b_1 _1430_ (.A(k_q[4]),
    .B_N(_0428_),
    .Y(_0429_));
 sky130_fd_sc_hd__o21ai_0 _1431_ (.A1(_0426_),
    .A2(_0429_),
    .B1(gate_cnt[10]),
    .Y(_0430_));
 sky130_fd_sc_hd__nand2_1 _1432_ (.A(k_q[0]),
    .B(k_q[1]),
    .Y(_0431_));
 sky130_fd_sc_hd__inv_1 _1433_ (.A(_0431_),
    .Y(_0432_));
 sky130_fd_sc_hd__a31oi_1 _1434_ (.A1(k_q[3]),
    .A2(k_q[2]),
    .A3(_0432_),
    .B1(k_q[4]),
    .Y(_0433_));
 sky130_fd_sc_hd__xor2_1 _1435_ (.A(gate_cnt[14]),
    .B(_0433_),
    .X(_0434_));
 sky130_fd_sc_hd__nand3_1 _1436_ (.A(k_q[3]),
    .B(k_q[2]),
    .C(k_q[4]),
    .Y(_0435_));
 sky130_fd_sc_hd__o21ai_0 _1437_ (.A1(_0427_),
    .A2(_0435_),
    .B1(gate_cnt[29]),
    .Y(_0436_));
 sky130_fd_sc_hd__xor2_1 _1438_ (.A(gate_cnt[30]),
    .B(_0436_),
    .X(_0437_));
 sky130_fd_sc_hd__nand3_1 _1439_ (.A(_0430_),
    .B(_0434_),
    .C(_0437_),
    .Y(_0438_));
 sky130_fd_sc_hd__a21oi_1 _1440_ (.A1(gate_cnt[8]),
    .A2(_0422_),
    .B1(_0438_),
    .Y(_0439_));
 sky130_fd_sc_hd__or2_2 _1441_ (.A(k_q[3]),
    .B(k_q[2]),
    .X(_0440_));
 sky130_fd_sc_hd__o21ai_0 _1442_ (.A1(_0418_),
    .A2(_0440_),
    .B1(k_q[4]),
    .Y(_0441_));
 sky130_fd_sc_hd__xnor2_1 _1443_ (.A(gate_cnt[16]),
    .B(_0441_),
    .Y(_0442_));
 sky130_fd_sc_hd__nor2_1 _1444_ (.A(k_q[1]),
    .B(_0440_),
    .Y(_0443_));
 sky130_fd_sc_hd__a211oi_1 _1445_ (.A1(gate_cnt[1]),
    .A2(_0443_),
    .B1(k_q[4]),
    .C1(gate_cnt[15]),
    .Y(_0444_));
 sky130_fd_sc_hd__a21oi_1 _1446_ (.A1(gate_cnt[15]),
    .A2(k_q[4]),
    .B1(_0444_),
    .Y(_0445_));
 sky130_fd_sc_hd__and2_1 _1447_ (.A(k_q[2]),
    .B(k_q[1]),
    .X(_0446_));
 sky130_fd_sc_hd__a21oi_1 _1448_ (.A1(k_q[0]),
    .A2(_0446_),
    .B1(_0424_),
    .Y(_0447_));
 sky130_fd_sc_hd__o21ai_0 _1449_ (.A1(k_q[3]),
    .A2(_0446_),
    .B1(k_q[4]),
    .Y(_0448_));
 sky130_fd_sc_hd__nor2_1 _1450_ (.A(k_q[3]),
    .B(k_q[0]),
    .Y(_0449_));
 sky130_fd_sc_hd__o21ai_0 _1451_ (.A1(_0448_),
    .A2(_0449_),
    .B1(gate_cnt[22]),
    .Y(_0450_));
 sky130_fd_sc_hd__o221ai_1 _1452_ (.A1(gate_cnt[8]),
    .A2(_0422_),
    .B1(_0447_),
    .B2(gate_cnt[6]),
    .C1(_0450_),
    .Y(_0451_));
 sky130_fd_sc_hd__o211ai_1 _1453_ (.A1(k_q[2]),
    .A2(k_q[1]),
    .B1(k_q[4]),
    .C1(k_q[3]),
    .Y(_0452_));
 sky130_fd_sc_hd__xnor2_1 _1454_ (.A(gate_cnt[25]),
    .B(_0452_),
    .Y(_0453_));
 sky130_fd_sc_hd__nor4_1 _1455_ (.A(_0442_),
    .B(_0445_),
    .C(_0451_),
    .D(_0453_),
    .Y(_0454_));
 sky130_fd_sc_hd__nor2_1 _1456_ (.A(k_q[3]),
    .B(_0418_),
    .Y(_0455_));
 sky130_fd_sc_hd__nand2_1 _1457_ (.A(k_q[4]),
    .B(_0440_),
    .Y(_0456_));
 sky130_fd_sc_hd__nor2_1 _1458_ (.A(_0455_),
    .B(_0456_),
    .Y(_0457_));
 sky130_fd_sc_hd__a21oi_1 _1459_ (.A1(k_q[2]),
    .A2(_0418_),
    .B1(_0424_),
    .Y(_0458_));
 sky130_fd_sc_hd__o21ai_0 _1460_ (.A1(_0457_),
    .A2(_0458_),
    .B1(gate_cnt[4]),
    .Y(_0459_));
 sky130_fd_sc_hd__inv_1 _1461_ (.A(gate_cnt[7]),
    .Y(_0460_));
 sky130_fd_sc_hd__nand2_1 _1462_ (.A(k_q[3]),
    .B(k_q[4]),
    .Y(_0461_));
 sky130_fd_sc_hd__nand2_1 _1463_ (.A(_0461_),
    .B(_0424_),
    .Y(_0462_));
 sky130_fd_sc_hd__nand2_1 _1464_ (.A(gate_cnt[7]),
    .B(_0462_),
    .Y(_0463_));
 sky130_fd_sc_hd__nor2_1 _1465_ (.A(k_q[2]),
    .B(_0424_),
    .Y(_0464_));
 sky130_fd_sc_hd__xor2_1 _1466_ (.A(gate_cnt[3]),
    .B(_0464_),
    .X(_0465_));
 sky130_fd_sc_hd__xor2_1 _1467_ (.A(gate_cnt[11]),
    .B(_0421_),
    .X(_0466_));
 sky130_fd_sc_hd__nand2_1 _1468_ (.A(gate_cnt[27]),
    .B(k_q[1]),
    .Y(_0467_));
 sky130_fd_sc_hd__xnor2_1 _1469_ (.A(gate_cnt[29]),
    .B(_0467_),
    .Y(_0468_));
 sky130_fd_sc_hd__a21oi_1 _1470_ (.A1(gate_cnt[23]),
    .A2(_0461_),
    .B1(_0468_),
    .Y(_0469_));
 sky130_fd_sc_hd__o2111ai_1 _1471_ (.A1(gate_cnt[23]),
    .A2(_0463_),
    .B1(_0465_),
    .C1(_0466_),
    .D1(_0469_),
    .Y(_0470_));
 sky130_fd_sc_hd__a2111oi_0 _1472_ (.A1(_0460_),
    .A2(_0424_),
    .B1(_0470_),
    .C1(start_pending),
    .D1(gate_cnt[31]),
    .Y(_0471_));
 sky130_fd_sc_hd__nand2b_1 _1473_ (.A_N(_0435_),
    .B(_0418_),
    .Y(_0472_));
 sky130_fd_sc_hd__xnor2_1 _1474_ (.A(_0321_),
    .B(_0472_),
    .Y(_0473_));
 sky130_fd_sc_hd__nand2_1 _1475_ (.A(_0464_),
    .B(_0431_),
    .Y(_0474_));
 sky130_fd_sc_hd__o21ai_0 _1476_ (.A1(_0440_),
    .A2(_0432_),
    .B1(k_q[4]),
    .Y(_0475_));
 sky130_fd_sc_hd__nand2_1 _1477_ (.A(_0474_),
    .B(_0475_),
    .Y(_0476_));
 sky130_fd_sc_hd__nand3b_1 _1478_ (.A_N(gate_cnt[18]),
    .B(_0476_),
    .C(gate_cnt[2]),
    .Y(_0477_));
 sky130_fd_sc_hd__o2111ai_1 _1479_ (.A1(gate_cnt[20]),
    .A2(_0459_),
    .B1(_0471_),
    .C1(_0473_),
    .D1(_0477_),
    .Y(_0478_));
 sky130_fd_sc_hd__nor2_1 _1480_ (.A(_0448_),
    .B(_0449_),
    .Y(_0479_));
 sky130_fd_sc_hd__o21ai_0 _1481_ (.A1(_0479_),
    .A2(_0447_),
    .B1(gate_cnt[6]),
    .Y(_0480_));
 sky130_fd_sc_hd__a21oi_1 _1482_ (.A1(_0464_),
    .A2(_0431_),
    .B1(gate_cnt[2]),
    .Y(_0481_));
 sky130_fd_sc_hd__xnor2_1 _1483_ (.A(gate_cnt[19]),
    .B(_0456_),
    .Y(_0482_));
 sky130_fd_sc_hd__o22ai_1 _1484_ (.A1(gate_cnt[9]),
    .A2(_0426_),
    .B1(_0458_),
    .B2(gate_cnt[4]),
    .Y(_0483_));
 sky130_fd_sc_hd__nor3_1 _1485_ (.A(_0481_),
    .B(_0482_),
    .C(_0483_),
    .Y(_0484_));
 sky130_fd_sc_hd__o21ai_0 _1486_ (.A1(gate_cnt[22]),
    .A2(_0480_),
    .B1(_0484_),
    .Y(_0485_));
 sky130_fd_sc_hd__nor2_1 _1487_ (.A(_0428_),
    .B(_0452_),
    .Y(_0486_));
 sky130_fd_sc_hd__xnor2_1 _1488_ (.A(_0329_),
    .B(_0486_),
    .Y(_0487_));
 sky130_fd_sc_hd__nor3_1 _1489_ (.A(gate_cnt[10]),
    .B(_0426_),
    .C(_0429_),
    .Y(_0488_));
 sky130_fd_sc_hd__xor2_1 _1490_ (.A(gate_cnt[21]),
    .B(_0448_),
    .X(_0489_));
 sky130_fd_sc_hd__a31oi_1 _1491_ (.A1(k_q[3]),
    .A2(k_q[2]),
    .A3(k_q[1]),
    .B1(k_q[4]),
    .Y(_0490_));
 sky130_fd_sc_hd__xor2_1 _1492_ (.A(gate_cnt[13]),
    .B(_0490_),
    .X(_0491_));
 sky130_fd_sc_hd__o21ai_0 _1493_ (.A1(k_q[1]),
    .A2(_0440_),
    .B1(k_q[4]),
    .Y(_0492_));
 sky130_fd_sc_hd__xnor2_1 _1494_ (.A(_0294_),
    .B(_0492_),
    .Y(_0493_));
 sky130_fd_sc_hd__o21bai_1 _1495_ (.A1(k_q[2]),
    .A2(_0418_),
    .B1_N(_0461_),
    .Y(_0494_));
 sky130_fd_sc_hd__xor2_1 _1496_ (.A(gate_cnt[24]),
    .B(_0494_),
    .X(_0495_));
 sky130_fd_sc_hd__nand4_1 _1497_ (.A(_0489_),
    .B(_0491_),
    .C(_0493_),
    .D(_0495_),
    .Y(_0496_));
 sky130_fd_sc_hd__o21ai_0 _1498_ (.A1(_0455_),
    .A2(_0456_),
    .B1(gate_cnt[20]),
    .Y(_0497_));
 sky130_fd_sc_hd__nor2_1 _1499_ (.A(_0424_),
    .B(_0446_),
    .Y(_0498_));
 sky130_fd_sc_hd__xor2_1 _1500_ (.A(gate_cnt[5]),
    .B(_0498_),
    .X(_0499_));
 sky130_fd_sc_hd__a31oi_1 _1501_ (.A1(k_q[3]),
    .A2(k_q[2]),
    .A3(_0418_),
    .B1(k_q[4]),
    .Y(_0500_));
 sky130_fd_sc_hd__xor2_1 _1502_ (.A(gate_cnt[12]),
    .B(_0500_),
    .X(_0501_));
 sky130_fd_sc_hd__nor3_1 _1503_ (.A(k_q[2]),
    .B(_0418_),
    .C(_0424_),
    .Y(_0502_));
 sky130_fd_sc_hd__xnor2_1 _1504_ (.A(gate_cnt[0]),
    .B(_0502_),
    .Y(_0503_));
 sky130_fd_sc_hd__a221oi_1 _1505_ (.A1(gate_cnt[9]),
    .A2(_0426_),
    .B1(_0475_),
    .B2(gate_cnt[18]),
    .C1(_0503_),
    .Y(_0504_));
 sky130_fd_sc_hd__nand4_1 _1506_ (.A(_0497_),
    .B(_0499_),
    .C(_0501_),
    .D(_0504_),
    .Y(_0505_));
 sky130_fd_sc_hd__nor3_1 _1507_ (.A(k_q[1]),
    .B(k_q[4]),
    .C(_0440_),
    .Y(_0506_));
 sky130_fd_sc_hd__xnor2_1 _1508_ (.A(_0324_),
    .B(_0435_),
    .Y(_0507_));
 sky130_fd_sc_hd__o211ai_1 _1509_ (.A1(gate_cnt[1]),
    .A2(_0506_),
    .B1(_0507_),
    .C1(_0763_),
    .Y(_0508_));
 sky130_fd_sc_hd__or4_1 _1510_ (.A(_0488_),
    .B(_0496_),
    .C(_0505_),
    .D(_0508_),
    .X(_0509_));
 sky130_fd_sc_hd__nor4_1 _1511_ (.A(_0478_),
    .B(_0485_),
    .C(_0487_),
    .D(_0509_),
    .Y(_0510_));
 sky130_fd_sc_hd__nor2_1 _1512_ (.A(gate_en),
    .B(_0370_),
    .Y(_0511_));
 sky130_fd_sc_hd__a31oi_1 _1513_ (.A1(_0439_),
    .A2(_0454_),
    .A3(_0510_),
    .B1(_0511_),
    .Y(_0219_));
 sky130_fd_sc_hd__mux2_2 _1514_ (.A0(cnt_o[6]),
    .A1(\count_r[0] [6]),
    .S(_0404_),
    .X(_0220_));
 sky130_fd_sc_hd__mux2_2 _1515_ (.A0(cnt_o[5]),
    .A1(\count_r[0] [5]),
    .S(_0404_),
    .X(_0221_));
 sky130_fd_sc_hd__mux2_2 _1516_ (.A0(cnt_o[4]),
    .A1(\count_r[0] [4]),
    .S(_0404_),
    .X(_0222_));
 sky130_fd_sc_hd__mux2_2 _1517_ (.A0(cnt_o[3]),
    .A1(\count_r[0] [3]),
    .S(_0404_),
    .X(_0223_));
 sky130_fd_sc_hd__mux2_2 _1518_ (.A0(cnt_o[2]),
    .A1(\count_r[0] [2]),
    .S(_0404_),
    .X(_0224_));
 sky130_fd_sc_hd__mux2_2 _1519_ (.A0(cnt_o[1]),
    .A1(\count_r[0] [1]),
    .S(_0404_),
    .X(_0225_));
 sky130_fd_sc_hd__mux2_2 _1520_ (.A0(cnt_o[0]),
    .A1(\count_r[0] [0]),
    .S(_0404_),
    .X(_0226_));
 sky130_fd_sc_hd__mux2_2 _1521_ (.A0(wdata[22]),
    .A1(\cal_r[0] [22]),
    .S(_0412_),
    .X(_0227_));
 sky130_fd_sc_hd__mux2_2 _1522_ (.A0(wdata[21]),
    .A1(\cal_r[0] [21]),
    .S(_0412_),
    .X(_0228_));
 sky130_fd_sc_hd__mux2_2 _1523_ (.A0(wdata[20]),
    .A1(\cal_r[0] [20]),
    .S(_0412_),
    .X(_0229_));
 sky130_fd_sc_hd__mux2_2 _1524_ (.A0(wdata[19]),
    .A1(\cal_r[0] [19]),
    .S(_0412_),
    .X(_0230_));
 sky130_fd_sc_hd__mux2_2 _1525_ (.A0(wdata[18]),
    .A1(\cal_r[0] [18]),
    .S(_0412_),
    .X(_0231_));
 sky130_fd_sc_hd__mux2_2 _1526_ (.A0(wdata[17]),
    .A1(\cal_r[0] [17]),
    .S(_0412_),
    .X(_0232_));
 sky130_fd_sc_hd__mux2_2 _1527_ (.A0(wdata[16]),
    .A1(\cal_r[0] [16]),
    .S(_0412_),
    .X(_0233_));
 sky130_fd_sc_hd__mux2_2 _1528_ (.A0(wdata[15]),
    .A1(\cal_r[0] [15]),
    .S(_0412_),
    .X(_0234_));
 sky130_fd_sc_hd__mux2_2 _1529_ (.A0(wdata[14]),
    .A1(\cal_r[0] [14]),
    .S(_0412_),
    .X(_0235_));
 sky130_fd_sc_hd__mux2_2 _1531_ (.A0(wdata[13]),
    .A1(\cal_r[0] [13]),
    .S(_0412_),
    .X(_0236_));
 sky130_fd_sc_hd__mux2_2 _1532_ (.A0(wdata[12]),
    .A1(\cal_r[0] [12]),
    .S(_0412_),
    .X(_0237_));
 sky130_fd_sc_hd__mux2_2 _1533_ (.A0(wdata[11]),
    .A1(\cal_r[0] [11]),
    .S(_0412_),
    .X(_0238_));
 sky130_fd_sc_hd__mux2_2 _1534_ (.A0(wdata[10]),
    .A1(\cal_r[0] [10]),
    .S(_0412_),
    .X(_0239_));
 sky130_fd_sc_hd__mux2_2 _1535_ (.A0(wdata[9]),
    .A1(\cal_r[0] [9]),
    .S(_0412_),
    .X(_0240_));
 sky130_fd_sc_hd__mux2_2 _1536_ (.A0(wdata[8]),
    .A1(\cal_r[0] [8]),
    .S(_0412_),
    .X(_0241_));
 sky130_fd_sc_hd__mux2_2 _1537_ (.A0(wdata[7]),
    .A1(\cal_r[0] [7]),
    .S(_0412_),
    .X(_0242_));
 sky130_fd_sc_hd__mux2_2 _1538_ (.A0(wdata[6]),
    .A1(\cal_r[0] [6]),
    .S(_0412_),
    .X(_0243_));
 sky130_fd_sc_hd__mux2_2 _1539_ (.A0(wdata[5]),
    .A1(\cal_r[0] [5]),
    .S(_0412_),
    .X(_0244_));
 sky130_fd_sc_hd__mux2_2 _1540_ (.A0(wdata[4]),
    .A1(\cal_r[0] [4]),
    .S(_0412_),
    .X(_0245_));
 sky130_fd_sc_hd__mux2_2 _1541_ (.A0(wdata[3]),
    .A1(\cal_r[0] [3]),
    .S(_0412_),
    .X(_0246_));
 sky130_fd_sc_hd__mux2_2 _1542_ (.A0(wdata[2]),
    .A1(\cal_r[0] [2]),
    .S(_0412_),
    .X(_0247_));
 sky130_fd_sc_hd__mux2_2 _1543_ (.A0(wdata[1]),
    .A1(\cal_r[0] [1]),
    .S(_0412_),
    .X(_0248_));
 sky130_fd_sc_hd__mux2_2 _1544_ (.A0(wdata[0]),
    .A1(\cal_r[0] [0]),
    .S(_0412_),
    .X(_0249_));
 sky130_fd_sc_hd__mux2_2 _1545_ (.A0(wdata[22]),
    .A1(\cal_r[3] [22]),
    .S(_0409_),
    .X(_0250_));
 sky130_fd_sc_hd__mux2_2 _1546_ (.A0(wdata[21]),
    .A1(\cal_r[3] [21]),
    .S(_0409_),
    .X(_0251_));
 sky130_fd_sc_hd__mux2_2 _1547_ (.A0(wdata[20]),
    .A1(\cal_r[3] [20]),
    .S(_0409_),
    .X(_0252_));
 sky130_fd_sc_hd__mux2_2 _1548_ (.A0(wdata[19]),
    .A1(\cal_r[3] [19]),
    .S(_0409_),
    .X(_0253_));
 sky130_fd_sc_hd__mux2_2 _1549_ (.A0(wdata[18]),
    .A1(\cal_r[3] [18]),
    .S(_0409_),
    .X(_0254_));
 sky130_fd_sc_hd__mux2_2 _1550_ (.A0(wdata[17]),
    .A1(\cal_r[3] [17]),
    .S(_0409_),
    .X(_0255_));
 sky130_fd_sc_hd__mux2_2 _1551_ (.A0(wdata[16]),
    .A1(\cal_r[3] [16]),
    .S(_0409_),
    .X(_0256_));
 sky130_fd_sc_hd__mux2_2 _1552_ (.A0(wdata[15]),
    .A1(\cal_r[3] [15]),
    .S(_0409_),
    .X(_0257_));
 sky130_fd_sc_hd__mux2_2 _1553_ (.A0(wdata[14]),
    .A1(\cal_r[3] [14]),
    .S(_0409_),
    .X(_0258_));
 sky130_fd_sc_hd__mux2_2 _1555_ (.A0(wdata[13]),
    .A1(\cal_r[3] [13]),
    .S(_0409_),
    .X(_0259_));
 sky130_fd_sc_hd__mux2_2 _1556_ (.A0(wdata[12]),
    .A1(\cal_r[3] [12]),
    .S(_0409_),
    .X(_0260_));
 sky130_fd_sc_hd__mux2_2 _1557_ (.A0(wdata[11]),
    .A1(\cal_r[3] [11]),
    .S(_0409_),
    .X(_0261_));
 sky130_fd_sc_hd__mux2_2 _1558_ (.A0(wdata[10]),
    .A1(\cal_r[3] [10]),
    .S(_0409_),
    .X(_0262_));
 sky130_fd_sc_hd__mux2_2 _1559_ (.A0(wdata[9]),
    .A1(\cal_r[3] [9]),
    .S(_0409_),
    .X(_0263_));
 sky130_fd_sc_hd__mux2_2 _1560_ (.A0(wdata[8]),
    .A1(\cal_r[3] [8]),
    .S(_0409_),
    .X(_0264_));
 sky130_fd_sc_hd__mux2_2 _1561_ (.A0(wdata[7]),
    .A1(\cal_r[3] [7]),
    .S(_0409_),
    .X(_0265_));
 sky130_fd_sc_hd__mux2_2 _1562_ (.A0(wdata[6]),
    .A1(\cal_r[3] [6]),
    .S(_0409_),
    .X(_0266_));
 sky130_fd_sc_hd__mux2_2 _1563_ (.A0(wdata[5]),
    .A1(\cal_r[3] [5]),
    .S(_0409_),
    .X(_0267_));
 sky130_fd_sc_hd__mux2_2 _1564_ (.A0(wdata[4]),
    .A1(\cal_r[3] [4]),
    .S(_0409_),
    .X(_0268_));
 sky130_fd_sc_hd__mux2_2 _1565_ (.A0(wdata[3]),
    .A1(\cal_r[3] [3]),
    .S(_0409_),
    .X(_0269_));
 sky130_fd_sc_hd__inv_1 _1566_ (.A(gate_cnt[31]),
    .Y(_0514_));
 sky130_fd_sc_hd__nor4_1 _1567_ (.A(_0328_),
    .B(_0329_),
    .C(_0324_),
    .D(_0338_),
    .Y(_0515_));
 sky130_fd_sc_hd__nand4_1 _1568_ (.A(gate_cnt[28]),
    .B(gate_cnt[29]),
    .C(gate_cnt[30]),
    .D(_0515_),
    .Y(_0516_));
 sky130_fd_sc_hd__o21ai_0 _1569_ (.A1(_0780_),
    .A2(_0516_),
    .B1(_0514_),
    .Y(_0517_));
 sky130_fd_sc_hd__o311a_1 _1570_ (.A1(_0514_),
    .A2(_0780_),
    .A3(_0516_),
    .B1(_0517_),
    .C1(_0325_),
    .X(_0270_));
 sky130_fd_sc_hd__mux2_2 _1571_ (.A0(wdata[2]),
    .A1(\cal_r[3] [2]),
    .S(_0409_),
    .X(_0271_));
 sky130_fd_sc_hd__mux2_2 _1572_ (.A0(wdata[1]),
    .A1(\cal_r[3] [1]),
    .S(_0409_),
    .X(_0272_));
 sky130_fd_sc_hd__mux2_2 _1573_ (.A0(wdata[0]),
    .A1(\cal_r[3] [0]),
    .S(_0409_),
    .X(_0273_));
 sky130_fd_sc_hd__mux2_2 _1574_ (.A0(wdata[7]),
    .A1(k_q[3]),
    .S(_0763_),
    .X(_0274_));
 sky130_fd_sc_hd__mux2_2 _1575_ (.A0(wdata[6]),
    .A1(k_q[2]),
    .S(_0763_),
    .X(_0275_));
 sky130_fd_sc_hd__mux2_2 _1576_ (.A0(wdata[5]),
    .A1(k_q[1]),
    .S(_0763_),
    .X(_0276_));
 sky130_fd_sc_hd__mux2_2 _1577_ (.A0(wdata[4]),
    .A1(k_q[0]),
    .S(_0763_),
    .X(_0277_));
 sky130_fd_sc_hd__mux2_2 _1578_ (.A0(wdata[2]),
    .A1(ctrl_sel[1]),
    .S(_0400_),
    .X(_0278_));
 sky130_fd_sc_hd__mux2_2 _1579_ (.A0(wdata[1]),
    .A1(ctrl_sel[0]),
    .S(_0400_),
    .X(_0279_));
 sky130_fd_sc_hd__mux2_2 _1580_ (.A0(wdata[2]),
    .A1(sel_q[1]),
    .S(_0763_),
    .X(_0280_));
 sky130_fd_sc_hd__mux2_2 _1581_ (.A0(wdata[1]),
    .A1(sel_q[0]),
    .S(_0763_),
    .X(_0281_));
 sky130_fd_sc_hd__mux2_2 _1582_ (.A0(wdata[22]),
    .A1(\cal_r[4] [22]),
    .S(_0774_),
    .X(_0282_));
 sky130_fd_sc_hd__mux2_2 _1583_ (.A0(wdata[21]),
    .A1(\cal_r[4] [21]),
    .S(_0774_),
    .X(_0283_));
 sky130_fd_sc_hd__mux2_2 _1584_ (.A0(wdata[20]),
    .A1(\cal_r[4] [20]),
    .S(_0774_),
    .X(_0284_));
 sky130_fd_sc_hd__mux2_2 _1585_ (.A0(wdata[19]),
    .A1(\cal_r[4] [19]),
    .S(_0774_),
    .X(_0285_));
 sky130_fd_sc_hd__mux2_2 _1586_ (.A0(wdata[18]),
    .A1(\cal_r[4] [18]),
    .S(_0774_),
    .X(_0286_));
 sky130_fd_sc_hd__mux2_2 _1587_ (.A0(wdata[17]),
    .A1(\cal_r[4] [17]),
    .S(_0774_),
    .X(_0287_));
 sky130_fd_sc_hd__mux2_2 _1588_ (.A0(wdata[16]),
    .A1(\cal_r[4] [16]),
    .S(_0774_),
    .X(_0288_));
 sky130_fd_sc_hd__mux2_2 _1589_ (.A0(wdata[15]),
    .A1(\cal_r[4] [15]),
    .S(_0774_),
    .X(_0289_));
 sky130_fd_sc_hd__mux2_2 _1590_ (.A0(wdata[14]),
    .A1(\cal_r[4] [14]),
    .S(_0774_),
    .X(_0290_));
 sky130_fd_sc_hd__mux2_2 _1591_ (.A0(wdata[13]),
    .A1(\cal_r[4] [13]),
    .S(_0774_),
    .X(_0291_));
 sky130_fd_sc_hd__dfrtp_1 _1592_ (.CLK(clknet_leaf_30_clk_ref),
    .D(_0083_),
    .RESET_B(rst_n),
    .Q(\count_r[2] [0]));
 sky130_fd_sc_hd__dfrtp_1 _1593_ (.CLK(clknet_leaf_31_clk_ref),
    .D(_0082_),
    .RESET_B(rst_n),
    .Q(\count_r[2] [1]));
 sky130_fd_sc_hd__dfrtp_1 _1594_ (.CLK(clknet_leaf_2_clk_ref),
    .D(_0081_),
    .RESET_B(rst_n),
    .Q(\count_r[2] [2]));
 sky130_fd_sc_hd__dfrtp_1 _1595_ (.CLK(clknet_leaf_20_clk_ref),
    .D(_0080_),
    .RESET_B(rst_n),
    .Q(\count_r[2] [3]));
 sky130_fd_sc_hd__dfrtp_1 _1596_ (.CLK(clknet_leaf_24_clk_ref),
    .D(_0079_),
    .RESET_B(rst_n),
    .Q(\count_r[2] [4]));
 sky130_fd_sc_hd__dfrtp_1 _1597_ (.CLK(clknet_leaf_15_clk_ref),
    .D(_0078_),
    .RESET_B(rst_n),
    .Q(\count_r[2] [5]));
 sky130_fd_sc_hd__dfrtp_1 _1598_ (.CLK(clknet_leaf_20_clk_ref),
    .D(_0077_),
    .RESET_B(rst_n),
    .Q(\count_r[2] [6]));
 sky130_fd_sc_hd__dfrtp_1 _1599_ (.CLK(clknet_leaf_15_clk_ref),
    .D(_0076_),
    .RESET_B(rst_n),
    .Q(\count_r[2] [7]));
 sky130_fd_sc_hd__dfrtp_1 _1600_ (.CLK(clknet_leaf_24_clk_ref),
    .D(_0075_),
    .RESET_B(rst_n),
    .Q(\count_r[2] [8]));
 sky130_fd_sc_hd__dfrtp_1 _1601_ (.CLK(clknet_leaf_22_clk_ref),
    .D(_0074_),
    .RESET_B(rst_n),
    .Q(\count_r[2] [9]));
 sky130_fd_sc_hd__dfrtp_1 _1602_ (.CLK(clknet_leaf_25_clk_ref),
    .D(_0073_),
    .RESET_B(rst_n),
    .Q(\count_r[2] [10]));
 sky130_fd_sc_hd__dfrtp_1 _1603_ (.CLK(clknet_leaf_26_clk_ref),
    .D(_0072_),
    .RESET_B(rst_n),
    .Q(\count_r[2] [11]));
 sky130_fd_sc_hd__dfrtp_1 _1604_ (.CLK(clknet_leaf_33_clk_ref),
    .D(_0071_),
    .RESET_B(rst_n),
    .Q(\count_r[2] [12]));
 sky130_fd_sc_hd__dfrtp_1 _1605_ (.CLK(clknet_leaf_26_clk_ref),
    .D(_0070_),
    .RESET_B(rst_n),
    .Q(\count_r[2] [13]));
 sky130_fd_sc_hd__dfrtp_1 _1606_ (.CLK(clknet_leaf_34_clk_ref),
    .D(_0069_),
    .RESET_B(rst_n),
    .Q(\count_r[2] [14]));
 sky130_fd_sc_hd__dfrtp_1 _1607_ (.CLK(clknet_leaf_28_clk_ref),
    .D(_0068_),
    .RESET_B(rst_n),
    .Q(\count_r[2] [15]));
 sky130_fd_sc_hd__dfrtp_1 _1608_ (.CLK(clknet_leaf_32_clk_ref),
    .D(_0067_),
    .RESET_B(rst_n),
    .Q(\count_r[2] [16]));
 sky130_fd_sc_hd__dfrtp_1 _1609_ (.CLK(clknet_leaf_28_clk_ref),
    .D(_0066_),
    .RESET_B(rst_n),
    .Q(\count_r[2] [17]));
 sky130_fd_sc_hd__dfrtp_1 _1610_ (.CLK(clknet_leaf_26_clk_ref),
    .D(_0065_),
    .RESET_B(rst_n),
    .Q(\count_r[2] [18]));
 sky130_fd_sc_hd__dfrtp_1 _1611_ (.CLK(clknet_leaf_34_clk_ref),
    .D(_0064_),
    .RESET_B(rst_n),
    .Q(\count_r[2] [19]));
 sky130_fd_sc_hd__dfrtp_1 _1612_ (.CLK(clknet_leaf_29_clk_ref),
    .D(_0063_),
    .RESET_B(rst_n),
    .Q(\count_r[2] [20]));
 sky130_fd_sc_hd__dfrtp_1 _1613_ (.CLK(clknet_leaf_32_clk_ref),
    .D(_0062_),
    .RESET_B(rst_n),
    .Q(\count_r[2] [21]));
 sky130_fd_sc_hd__dfrtp_1 _1614_ (.CLK(clknet_leaf_31_clk_ref),
    .D(_0061_),
    .RESET_B(rst_n),
    .Q(\count_r[2] [22]));
 sky130_fd_sc_hd__dfrtp_1 _1615_ (.CLK(clknet_leaf_29_clk_ref),
    .D(_0199_),
    .RESET_B(rst_n),
    .Q(\count_r[2] [23]));
 sky130_fd_sc_hd__dfrtp_1 _1616_ (.CLK(clknet_leaf_23_clk_ref),
    .D(_0060_),
    .RESET_B(rst_n),
    .Q(\count_r[4] [0]));
 sky130_fd_sc_hd__dfrtp_1 _1617_ (.CLK(clknet_leaf_30_clk_ref),
    .D(_0059_),
    .RESET_B(rst_n),
    .Q(\count_r[4] [1]));
 sky130_fd_sc_hd__dfrtp_1 _1618_ (.CLK(clknet_leaf_31_clk_ref),
    .D(_0058_),
    .RESET_B(rst_n),
    .Q(\count_r[4] [2]));
 sky130_fd_sc_hd__dfrtp_1 _1619_ (.CLK(clknet_leaf_21_clk_ref),
    .D(_0057_),
    .RESET_B(rst_n),
    .Q(\count_r[4] [3]));
 sky130_fd_sc_hd__dfrtp_1 _1620_ (.CLK(clknet_leaf_21_clk_ref),
    .D(_0056_),
    .RESET_B(rst_n),
    .Q(\count_r[4] [4]));
 sky130_fd_sc_hd__dfrtp_1 _1621_ (.CLK(clknet_leaf_23_clk_ref),
    .D(_0055_),
    .RESET_B(rst_n),
    .Q(\count_r[4] [5]));
 sky130_fd_sc_hd__dfrtp_1 _1622_ (.CLK(clknet_leaf_21_clk_ref),
    .D(_0054_),
    .RESET_B(rst_n),
    .Q(\count_r[4] [6]));
 sky130_fd_sc_hd__dfrtp_1 _1623_ (.CLK(clknet_leaf_15_clk_ref),
    .D(_0053_),
    .RESET_B(rst_n),
    .Q(\count_r[4] [7]));
 sky130_fd_sc_hd__dfrtp_1 _1624_ (.CLK(clknet_leaf_23_clk_ref),
    .D(_0052_),
    .RESET_B(rst_n),
    .Q(\count_r[4] [8]));
 sky130_fd_sc_hd__dfrtp_1 _1625_ (.CLK(clknet_leaf_23_clk_ref),
    .D(_0051_),
    .RESET_B(rst_n),
    .Q(\count_r[4] [9]));
 sky130_fd_sc_hd__dfrtp_1 _1626_ (.CLK(clknet_leaf_24_clk_ref),
    .D(_0050_),
    .RESET_B(rst_n),
    .Q(\count_r[4] [10]));
 sky130_fd_sc_hd__dfrtp_1 _1627_ (.CLK(clknet_leaf_25_clk_ref),
    .D(_0049_),
    .RESET_B(rst_n),
    .Q(\count_r[4] [11]));
 sky130_fd_sc_hd__dfrtp_1 _1628_ (.CLK(clknet_leaf_29_clk_ref),
    .D(_0048_),
    .RESET_B(rst_n),
    .Q(\count_r[4] [12]));
 sky130_fd_sc_hd__dfrtp_1 _1629_ (.CLK(clknet_leaf_26_clk_ref),
    .D(_0047_),
    .RESET_B(rst_n),
    .Q(\count_r[4] [13]));
 sky130_fd_sc_hd__dfrtp_1 _1630_ (.CLK(clknet_leaf_33_clk_ref),
    .D(_0046_),
    .RESET_B(rst_n),
    .Q(\count_r[4] [14]));
 sky130_fd_sc_hd__dfrtp_1 _1631_ (.CLK(clknet_leaf_28_clk_ref),
    .D(_0045_),
    .RESET_B(rst_n),
    .Q(\count_r[4] [15]));
 sky130_fd_sc_hd__dfrtp_1 _1632_ (.CLK(clknet_leaf_32_clk_ref),
    .D(_0044_),
    .RESET_B(rst_n),
    .Q(\count_r[4] [16]));
 sky130_fd_sc_hd__dfrtp_1 _1633_ (.CLK(clknet_leaf_27_clk_ref),
    .D(_0043_),
    .RESET_B(rst_n),
    .Q(\count_r[4] [17]));
 sky130_fd_sc_hd__dfrtp_1 _1634_ (.CLK(clknet_leaf_26_clk_ref),
    .D(_0042_),
    .RESET_B(rst_n),
    .Q(\count_r[4] [18]));
 sky130_fd_sc_hd__dfrtp_1 _1635_ (.CLK(clknet_leaf_33_clk_ref),
    .D(_0041_),
    .RESET_B(rst_n),
    .Q(\count_r[4] [19]));
 sky130_fd_sc_hd__dfrtp_1 _1636_ (.CLK(clknet_leaf_27_clk_ref),
    .D(_0040_),
    .RESET_B(rst_n),
    .Q(\count_r[4] [20]));
 sky130_fd_sc_hd__dfrtp_1 _1637_ (.CLK(clknet_leaf_32_clk_ref),
    .D(_0039_),
    .RESET_B(rst_n),
    .Q(\count_r[4] [21]));
 sky130_fd_sc_hd__dfrtp_1 _1638_ (.CLK(clknet_leaf_32_clk_ref),
    .D(_0038_),
    .RESET_B(rst_n),
    .Q(\count_r[4] [22]));
 sky130_fd_sc_hd__dfrtp_1 _1639_ (.CLK(clknet_leaf_31_clk_ref),
    .D(_0200_),
    .RESET_B(rst_n),
    .Q(\count_r[4] [23]));
 sky130_fd_sc_hd__dfrtp_1 _1640_ (.CLK(clknet_leaf_8_clk_ref),
    .D(_0035_),
    .RESET_B(rst_n),
    .Q(\cal_r[2] [0]));
 sky130_fd_sc_hd__dfrtp_1 _1641_ (.CLK(clknet_leaf_5_clk_ref),
    .D(_0034_),
    .RESET_B(rst_n),
    .Q(\cal_r[2] [1]));
 sky130_fd_sc_hd__dfrtp_1 _1642_ (.CLK(clknet_leaf_3_clk_ref),
    .D(_0033_),
    .RESET_B(rst_n),
    .Q(\cal_r[2] [2]));
 sky130_fd_sc_hd__dfrtp_1 _1643_ (.CLK(clknet_leaf_7_clk_ref),
    .D(_0032_),
    .RESET_B(rst_n),
    .Q(\cal_r[2] [3]));
 sky130_fd_sc_hd__dfrtp_1 _1644_ (.CLK(clknet_leaf_11_clk_ref),
    .D(_0031_),
    .RESET_B(rst_n),
    .Q(\cal_r[2] [4]));
 sky130_fd_sc_hd__dfrtp_1 _1645_ (.CLK(clknet_leaf_11_clk_ref),
    .D(_0030_),
    .RESET_B(rst_n),
    .Q(\cal_r[2] [5]));
 sky130_fd_sc_hd__dfrtp_1 _1646_ (.CLK(clknet_leaf_13_clk_ref),
    .D(_0029_),
    .RESET_B(rst_n),
    .Q(\cal_r[2] [6]));
 sky130_fd_sc_hd__dfrtp_1 _1647_ (.CLK(clknet_leaf_11_clk_ref),
    .D(_0028_),
    .RESET_B(rst_n),
    .Q(\cal_r[2] [7]));
 sky130_fd_sc_hd__dfrtp_1 _1648_ (.CLK(clknet_leaf_3_clk_ref),
    .D(_0027_),
    .RESET_B(rst_n),
    .Q(\cal_r[2] [8]));
 sky130_fd_sc_hd__dfrtp_1 _1649_ (.CLK(clknet_leaf_10_clk_ref),
    .D(_0026_),
    .RESET_B(rst_n),
    .Q(\cal_r[2] [9]));
 sky130_fd_sc_hd__dfrtp_1 _1650_ (.CLK(clknet_leaf_5_clk_ref),
    .D(_0025_),
    .RESET_B(rst_n),
    .Q(\cal_r[2] [10]));
 sky130_fd_sc_hd__dfrtp_1 _1651_ (.CLK(clknet_leaf_8_clk_ref),
    .D(_0024_),
    .RESET_B(rst_n),
    .Q(\cal_r[2] [11]));
 sky130_fd_sc_hd__dfrtp_1 _1652_ (.CLK(clknet_leaf_9_clk_ref),
    .D(_0023_),
    .RESET_B(rst_n),
    .Q(\cal_r[2] [12]));
 sky130_fd_sc_hd__dfrtp_1 _1653_ (.CLK(clknet_leaf_34_clk_ref),
    .D(_0022_),
    .RESET_B(rst_n),
    .Q(\cal_r[2] [13]));
 sky130_fd_sc_hd__dfrtp_1 _1654_ (.CLK(clknet_leaf_36_clk_ref),
    .D(_0021_),
    .RESET_B(rst_n),
    .Q(\cal_r[2] [14]));
 sky130_fd_sc_hd__dfrtp_1 _1655_ (.CLK(clknet_leaf_0_clk_ref),
    .D(_0020_),
    .RESET_B(rst_n),
    .Q(\cal_r[2] [15]));
 sky130_fd_sc_hd__dfrtp_1 _1656_ (.CLK(clknet_leaf_39_clk_ref),
    .D(_0019_),
    .RESET_B(rst_n),
    .Q(\cal_r[2] [16]));
 sky130_fd_sc_hd__dfrtp_1 _1657_ (.CLK(clknet_leaf_38_clk_ref),
    .D(_0018_),
    .RESET_B(rst_n),
    .Q(\cal_r[2] [17]));
 sky130_fd_sc_hd__dfrtp_1 _1658_ (.CLK(clknet_leaf_37_clk_ref),
    .D(_0017_),
    .RESET_B(rst_n),
    .Q(\cal_r[2] [18]));
 sky130_fd_sc_hd__dfrtp_1 _1659_ (.CLK(clknet_leaf_37_clk_ref),
    .D(_0016_),
    .RESET_B(rst_n),
    .Q(\cal_r[2] [19]));
 sky130_fd_sc_hd__dfrtp_1 _1660_ (.CLK(clknet_leaf_6_clk_ref),
    .D(_0015_),
    .RESET_B(rst_n),
    .Q(\cal_r[2] [20]));
 sky130_fd_sc_hd__dfrtp_1 _1661_ (.CLK(clknet_leaf_38_clk_ref),
    .D(_0014_),
    .RESET_B(rst_n),
    .Q(\cal_r[2] [21]));
 sky130_fd_sc_hd__dfrtp_1 _1662_ (.CLK(clknet_leaf_8_clk_ref),
    .D(_0013_),
    .RESET_B(rst_n),
    .Q(\cal_r[2] [22]));
 sky130_fd_sc_hd__dfrtp_1 _1663_ (.CLK(clknet_leaf_9_clk_ref),
    .D(_0202_),
    .RESET_B(rst_n),
    .Q(\cal_r[2] [23]));
 sky130_fd_sc_hd__dfrtp_1 _1664_ (.CLK(clknet_leaf_10_clk_ref),
    .D(_0012_),
    .RESET_B(rst_n),
    .Q(\cal_r[4] [0]));
 sky130_fd_sc_hd__dfrtp_1 _1665_ (.CLK(clknet_leaf_6_clk_ref),
    .D(_0011_),
    .RESET_B(rst_n),
    .Q(\cal_r[4] [1]));
 sky130_fd_sc_hd__dfrtp_1 _1666_ (.CLK(clknet_leaf_4_clk_ref),
    .D(_0010_),
    .RESET_B(rst_n),
    .Q(\cal_r[4] [2]));
 sky130_fd_sc_hd__dfrtp_1 _1667_ (.CLK(clknet_leaf_7_clk_ref),
    .D(_0009_),
    .RESET_B(rst_n),
    .Q(\cal_r[4] [3]));
 sky130_fd_sc_hd__dfrtp_1 _1668_ (.CLK(clknet_leaf_12_clk_ref),
    .D(_0008_),
    .RESET_B(rst_n),
    .Q(\cal_r[4] [4]));
 sky130_fd_sc_hd__dfrtp_1 _1669_ (.CLK(clknet_leaf_11_clk_ref),
    .D(_0007_),
    .RESET_B(rst_n),
    .Q(\cal_r[4] [5]));
 sky130_fd_sc_hd__dfrtp_1 _1670_ (.CLK(clknet_leaf_13_clk_ref),
    .D(_0006_),
    .RESET_B(rst_n),
    .Q(\cal_r[4] [6]));
 sky130_fd_sc_hd__dfrtp_1 _1671_ (.CLK(clknet_leaf_13_clk_ref),
    .D(_0005_),
    .RESET_B(rst_n),
    .Q(\cal_r[4] [7]));
 sky130_fd_sc_hd__dfrtp_1 _1672_ (.CLK(clknet_leaf_14_clk_ref),
    .D(_0004_),
    .RESET_B(rst_n),
    .Q(\cal_r[4] [8]));
 sky130_fd_sc_hd__dfrtp_1 _1673_ (.CLK(clknet_leaf_10_clk_ref),
    .D(_0003_),
    .RESET_B(rst_n),
    .Q(\cal_r[4] [9]));
 sky130_fd_sc_hd__dfrtp_1 _1674_ (.CLK(clknet_leaf_0_clk_ref),
    .D(_0002_),
    .RESET_B(rst_n),
    .Q(\cal_r[4] [10]));
 sky130_fd_sc_hd__dfrtp_1 _1675_ (.CLK(clknet_leaf_6_clk_ref),
    .D(_0001_),
    .RESET_B(rst_n),
    .Q(\cal_r[4] [11]));
 sky130_fd_sc_hd__dfrtp_1 _1676_ (.CLK(clknet_leaf_9_clk_ref),
    .D(_0000_),
    .RESET_B(rst_n),
    .Q(\cal_r[4] [12]));
 sky130_fd_sc_hd__dfrtp_1 _1677_ (.CLK(clknet_leaf_36_clk_ref),
    .D(_0291_),
    .RESET_B(rst_n),
    .Q(\cal_r[4] [13]));
 sky130_fd_sc_hd__dfrtp_1 _1678_ (.CLK(clknet_leaf_35_clk_ref),
    .D(_0290_),
    .RESET_B(rst_n),
    .Q(\cal_r[4] [14]));
 sky130_fd_sc_hd__dfrtp_1 _1679_ (.CLK(clknet_leaf_39_clk_ref),
    .D(_0289_),
    .RESET_B(rst_n),
    .Q(\cal_r[4] [15]));
 sky130_fd_sc_hd__dfrtp_1 _1680_ (.CLK(clknet_leaf_39_clk_ref),
    .D(_0288_),
    .RESET_B(rst_n),
    .Q(\cal_r[4] [16]));
 sky130_fd_sc_hd__dfrtp_1 _1681_ (.CLK(clknet_leaf_1_clk_ref),
    .D(_0287_),
    .RESET_B(rst_n),
    .Q(\cal_r[4] [17]));
 sky130_fd_sc_hd__dfrtp_1 _1682_ (.CLK(clknet_leaf_37_clk_ref),
    .D(_0286_),
    .RESET_B(rst_n),
    .Q(\cal_r[4] [18]));
 sky130_fd_sc_hd__dfrtp_1 _1683_ (.CLK(clknet_leaf_37_clk_ref),
    .D(_0285_),
    .RESET_B(rst_n),
    .Q(\cal_r[4] [19]));
 sky130_fd_sc_hd__dfrtp_1 _1684_ (.CLK(clknet_leaf_5_clk_ref),
    .D(_0284_),
    .RESET_B(rst_n),
    .Q(\cal_r[4] [20]));
 sky130_fd_sc_hd__dfrtp_1 _1685_ (.CLK(clknet_leaf_38_clk_ref),
    .D(_0283_),
    .RESET_B(rst_n),
    .Q(\cal_r[4] [21]));
 sky130_fd_sc_hd__dfrtp_1 _1686_ (.CLK(clknet_leaf_8_clk_ref),
    .D(_0282_),
    .RESET_B(rst_n),
    .Q(\cal_r[4] [22]));
 sky130_fd_sc_hd__dfrtp_1 _1687_ (.CLK(clknet_leaf_9_clk_ref),
    .D(_0203_),
    .RESET_B(rst_n),
    .Q(\cal_r[4] [23]));
 sky130_fd_sc_hd__dfrtp_1 _1688_ (.CLK(clknet_leaf_5_clk_ref),
    .D(_0281_),
    .RESET_B(rst_n),
    .Q(sel_q[0]));
 sky130_fd_sc_hd__dfrtp_1 _1689_ (.CLK(clknet_leaf_3_clk_ref),
    .D(_0280_),
    .RESET_B(rst_n),
    .Q(sel_q[1]));
 sky130_fd_sc_hd__dfrtp_1 _1690_ (.CLK(clknet_leaf_1_clk_ref),
    .D(_0204_),
    .RESET_B(rst_n),
    .Q(sel_q[2]));
 sky130_fd_sc_hd__dfrtp_1 _1691_ (.CLK(clknet_leaf_5_clk_ref),
    .D(_0279_),
    .RESET_B(rst_n),
    .Q(ctrl_sel[0]));
 sky130_fd_sc_hd__dfrtp_1 _1692_ (.CLK(clknet_leaf_3_clk_ref),
    .D(_0278_),
    .RESET_B(rst_n),
    .Q(ctrl_sel[1]));
 sky130_fd_sc_hd__dfrtp_1 _1693_ (.CLK(clknet_leaf_4_clk_ref),
    .D(_0205_),
    .RESET_B(rst_n),
    .Q(ctrl_sel[2]));
 sky130_fd_sc_hd__dfrtp_1 _1694_ (.CLK(clknet_leaf_13_clk_ref),
    .D(_0277_),
    .RESET_B(rst_n),
    .Q(k_q[0]));
 sky130_fd_sc_hd__dfstp_2 _1695_ (.CLK(clknet_leaf_12_clk_ref),
    .D(_0276_),
    .SET_B(rst_n),
    .Q(k_q[1]));
 sky130_fd_sc_hd__dfrtp_1 _1696_ (.CLK(clknet_leaf_15_clk_ref),
    .D(_0275_),
    .RESET_B(rst_n),
    .Q(k_q[2]));
 sky130_fd_sc_hd__dfstp_2 _1697_ (.CLK(clknet_leaf_13_clk_ref),
    .D(_0274_),
    .SET_B(rst_n),
    .Q(k_q[3]));
 sky130_fd_sc_hd__dfrtp_1 _1698_ (.CLK(clknet_leaf_15_clk_ref),
    .D(_0207_),
    .RESET_B(rst_n),
    .Q(k_q[4]));
 sky130_fd_sc_hd__dfrtp_1 _1699_ (.CLK(clknet_leaf_10_clk_ref),
    .D(_0273_),
    .RESET_B(rst_n),
    .Q(\cal_r[3] [0]));
 sky130_fd_sc_hd__dfrtp_1 _1700_ (.CLK(clknet_leaf_4_clk_ref),
    .D(_0272_),
    .RESET_B(rst_n),
    .Q(\cal_r[3] [1]));
 sky130_fd_sc_hd__dfrtp_1 _1701_ (.CLK(clknet_leaf_2_clk_ref),
    .D(_0271_),
    .RESET_B(rst_n),
    .Q(\cal_r[3] [2]));
 sky130_fd_sc_hd__dfrtp_1 _1702_ (.CLK(clknet_leaf_7_clk_ref),
    .D(_0269_),
    .RESET_B(rst_n),
    .Q(\cal_r[3] [3]));
 sky130_fd_sc_hd__dfrtp_1 _1703_ (.CLK(clknet_leaf_12_clk_ref),
    .D(_0268_),
    .RESET_B(rst_n),
    .Q(\cal_r[3] [4]));
 sky130_fd_sc_hd__dfrtp_1 _1704_ (.CLK(clknet_leaf_12_clk_ref),
    .D(_0267_),
    .RESET_B(rst_n),
    .Q(\cal_r[3] [5]));
 sky130_fd_sc_hd__dfrtp_1 _1705_ (.CLK(clknet_leaf_4_clk_ref),
    .D(_0266_),
    .RESET_B(rst_n),
    .Q(\cal_r[3] [6]));
 sky130_fd_sc_hd__dfrtp_1 _1706_ (.CLK(clknet_leaf_14_clk_ref),
    .D(_0265_),
    .RESET_B(rst_n),
    .Q(\cal_r[3] [7]));
 sky130_fd_sc_hd__dfrtp_1 _1707_ (.CLK(clknet_leaf_14_clk_ref),
    .D(_0264_),
    .RESET_B(rst_n),
    .Q(\cal_r[3] [8]));
 sky130_fd_sc_hd__dfrtp_1 _1708_ (.CLK(clknet_leaf_10_clk_ref),
    .D(_0263_),
    .RESET_B(rst_n),
    .Q(\cal_r[3] [9]));
 sky130_fd_sc_hd__dfrtp_1 _1709_ (.CLK(clknet_leaf_0_clk_ref),
    .D(_0262_),
    .RESET_B(rst_n),
    .Q(\cal_r[3] [10]));
 sky130_fd_sc_hd__dfrtp_1 _1710_ (.CLK(clknet_leaf_7_clk_ref),
    .D(_0261_),
    .RESET_B(rst_n),
    .Q(\cal_r[3] [11]));
 sky130_fd_sc_hd__dfrtp_1 _1711_ (.CLK(clknet_leaf_9_clk_ref),
    .D(_0260_),
    .RESET_B(rst_n),
    .Q(\cal_r[3] [12]));
 sky130_fd_sc_hd__dfrtp_1 _1712_ (.CLK(clknet_leaf_35_clk_ref),
    .D(_0259_),
    .RESET_B(rst_n),
    .Q(\cal_r[3] [13]));
 sky130_fd_sc_hd__dfrtp_1 _1713_ (.CLK(clknet_leaf_36_clk_ref),
    .D(_0258_),
    .RESET_B(rst_n),
    .Q(\cal_r[3] [14]));
 sky130_fd_sc_hd__dfrtp_1 _1714_ (.CLK(clknet_leaf_0_clk_ref),
    .D(_0257_),
    .RESET_B(rst_n),
    .Q(\cal_r[3] [15]));
 sky130_fd_sc_hd__dfrtp_1 _1715_ (.CLK(clknet_leaf_38_clk_ref),
    .D(_0256_),
    .RESET_B(rst_n),
    .Q(\cal_r[3] [16]));
 sky130_fd_sc_hd__dfrtp_1 _1716_ (.CLK(clknet_leaf_2_clk_ref),
    .D(_0255_),
    .RESET_B(rst_n),
    .Q(\cal_r[3] [17]));
 sky130_fd_sc_hd__dfrtp_1 _1717_ (.CLK(clknet_leaf_36_clk_ref),
    .D(_0254_),
    .RESET_B(rst_n),
    .Q(\cal_r[3] [18]));
 sky130_fd_sc_hd__dfrtp_1 _1718_ (.CLK(clknet_leaf_37_clk_ref),
    .D(_0253_),
    .RESET_B(rst_n),
    .Q(\cal_r[3] [19]));
 sky130_fd_sc_hd__dfrtp_1 _1719_ (.CLK(clknet_leaf_6_clk_ref),
    .D(_0252_),
    .RESET_B(rst_n),
    .Q(\cal_r[3] [20]));
 sky130_fd_sc_hd__dfrtp_1 _1720_ (.CLK(clknet_leaf_38_clk_ref),
    .D(_0251_),
    .RESET_B(rst_n),
    .Q(\cal_r[3] [21]));
 sky130_fd_sc_hd__dfrtp_1 _1721_ (.CLK(clknet_leaf_6_clk_ref),
    .D(_0250_),
    .RESET_B(rst_n),
    .Q(\cal_r[3] [22]));
 sky130_fd_sc_hd__dfrtp_1 _1722_ (.CLK(clknet_leaf_10_clk_ref),
    .D(_0208_),
    .RESET_B(rst_n),
    .Q(\cal_r[3] [23]));
 sky130_fd_sc_hd__dfrtp_1 _1723_ (.CLK(clknet_leaf_7_clk_ref),
    .D(_0249_),
    .RESET_B(rst_n),
    .Q(\cal_r[0] [0]));
 sky130_fd_sc_hd__dfrtp_1 _1724_ (.CLK(clknet_leaf_5_clk_ref),
    .D(_0248_),
    .RESET_B(rst_n),
    .Q(\cal_r[0] [1]));
 sky130_fd_sc_hd__dfrtp_1 _1725_ (.CLK(clknet_leaf_1_clk_ref),
    .D(_0247_),
    .RESET_B(rst_n),
    .Q(\cal_r[0] [2]));
 sky130_fd_sc_hd__dfrtp_1 _1726_ (.CLK(clknet_leaf_7_clk_ref),
    .D(_0246_),
    .RESET_B(rst_n),
    .Q(\cal_r[0] [3]));
 sky130_fd_sc_hd__dfrtp_1 _1727_ (.CLK(clknet_leaf_11_clk_ref),
    .D(_0245_),
    .RESET_B(rst_n),
    .Q(\cal_r[0] [4]));
 sky130_fd_sc_hd__dfrtp_1 _1728_ (.CLK(clknet_leaf_11_clk_ref),
    .D(_0244_),
    .RESET_B(rst_n),
    .Q(\cal_r[0] [5]));
 sky130_fd_sc_hd__dfrtp_1 _1729_ (.CLK(clknet_leaf_4_clk_ref),
    .D(_0243_),
    .RESET_B(rst_n),
    .Q(\cal_r[0] [6]));
 sky130_fd_sc_hd__dfrtp_1 _1730_ (.CLK(clknet_leaf_13_clk_ref),
    .D(_0242_),
    .RESET_B(rst_n),
    .Q(\cal_r[0] [7]));
 sky130_fd_sc_hd__dfrtp_1 _1731_ (.CLK(clknet_leaf_4_clk_ref),
    .D(_0241_),
    .RESET_B(rst_n),
    .Q(\cal_r[0] [8]));
 sky130_fd_sc_hd__dfrtp_1 _1732_ (.CLK(clknet_leaf_10_clk_ref),
    .D(_0240_),
    .RESET_B(rst_n),
    .Q(\cal_r[0] [9]));
 sky130_fd_sc_hd__dfrtp_1 _1733_ (.CLK(clknet_leaf_0_clk_ref),
    .D(_0239_),
    .RESET_B(rst_n),
    .Q(\cal_r[0] [10]));
 sky130_fd_sc_hd__dfrtp_1 _1734_ (.CLK(clknet_leaf_6_clk_ref),
    .D(_0238_),
    .RESET_B(rst_n),
    .Q(\cal_r[0] [11]));
 sky130_fd_sc_hd__dfrtp_1 _1735_ (.CLK(clknet_leaf_8_clk_ref),
    .D(_0237_),
    .RESET_B(rst_n),
    .Q(\cal_r[0] [12]));
 sky130_fd_sc_hd__dfrtp_1 _1736_ (.CLK(clknet_leaf_35_clk_ref),
    .D(_0236_),
    .RESET_B(rst_n),
    .Q(\cal_r[0] [13]));
 sky130_fd_sc_hd__dfrtp_1 _1737_ (.CLK(clknet_leaf_35_clk_ref),
    .D(_0235_),
    .RESET_B(rst_n),
    .Q(\cal_r[0] [14]));
 sky130_fd_sc_hd__dfrtp_1 _1738_ (.CLK(clknet_leaf_0_clk_ref),
    .D(_0234_),
    .RESET_B(rst_n),
    .Q(\cal_r[0] [15]));
 sky130_fd_sc_hd__dfrtp_1 _1739_ (.CLK(clknet_leaf_39_clk_ref),
    .D(_0233_),
    .RESET_B(rst_n),
    .Q(\cal_r[0] [16]));
 sky130_fd_sc_hd__dfrtp_1 _1740_ (.CLK(clknet_leaf_2_clk_ref),
    .D(_0232_),
    .RESET_B(rst_n),
    .Q(\cal_r[0] [17]));
 sky130_fd_sc_hd__dfrtp_1 _1741_ (.CLK(clknet_leaf_36_clk_ref),
    .D(_0231_),
    .RESET_B(rst_n),
    .Q(\cal_r[0] [18]));
 sky130_fd_sc_hd__dfrtp_1 _1742_ (.CLK(clknet_leaf_37_clk_ref),
    .D(_0230_),
    .RESET_B(rst_n),
    .Q(\cal_r[0] [19]));
 sky130_fd_sc_hd__dfrtp_1 _1743_ (.CLK(clknet_leaf_5_clk_ref),
    .D(_0229_),
    .RESET_B(rst_n),
    .Q(\cal_r[0] [20]));
 sky130_fd_sc_hd__dfrtp_1 _1744_ (.CLK(clknet_leaf_38_clk_ref),
    .D(_0228_),
    .RESET_B(rst_n),
    .Q(\cal_r[0] [21]));
 sky130_fd_sc_hd__dfrtp_1 _1745_ (.CLK(clknet_leaf_8_clk_ref),
    .D(_0227_),
    .RESET_B(rst_n),
    .Q(\cal_r[0] [22]));
 sky130_fd_sc_hd__dfrtp_1 _1746_ (.CLK(clknet_leaf_8_clk_ref),
    .D(_0209_),
    .RESET_B(rst_n),
    .Q(\cal_r[0] [23]));
 sky130_fd_sc_hd__dfrtp_1 _1747_ (.CLK(clknet_leaf_1_clk_ref),
    .D(_0210_),
    .RESET_B(rst_n),
    .Q(busy_r));
 sky130_fd_sc_hd__dfrtp_1 _1748_ (.CLK(clknet_leaf_24_clk_ref),
    .D(_0226_),
    .RESET_B(rst_n),
    .Q(\count_r[0] [0]));
 sky130_fd_sc_hd__dfrtp_1 _1749_ (.CLK(clknet_leaf_30_clk_ref),
    .D(_0225_),
    .RESET_B(rst_n),
    .Q(\count_r[0] [1]));
 sky130_fd_sc_hd__dfrtp_1 _1750_ (.CLK(clknet_leaf_2_clk_ref),
    .D(_0224_),
    .RESET_B(rst_n),
    .Q(\count_r[0] [2]));
 sky130_fd_sc_hd__dfrtp_1 _1751_ (.CLK(clknet_leaf_22_clk_ref),
    .D(_0223_),
    .RESET_B(rst_n),
    .Q(\count_r[0] [3]));
 sky130_fd_sc_hd__dfrtp_1 _1752_ (.CLK(clknet_leaf_25_clk_ref),
    .D(_0222_),
    .RESET_B(rst_n),
    .Q(\count_r[0] [4]));
 sky130_fd_sc_hd__dfrtp_1 _1753_ (.CLK(clknet_leaf_16_clk_ref),
    .D(_0221_),
    .RESET_B(rst_n),
    .Q(\count_r[0] [5]));
 sky130_fd_sc_hd__dfrtp_1 _1754_ (.CLK(clknet_leaf_22_clk_ref),
    .D(_0220_),
    .RESET_B(rst_n),
    .Q(\count_r[0] [6]));
 sky130_fd_sc_hd__dfrtp_1 _1755_ (.CLK(clknet_leaf_15_clk_ref),
    .D(_0218_),
    .RESET_B(rst_n),
    .Q(\count_r[0] [7]));
 sky130_fd_sc_hd__dfrtp_1 _1756_ (.CLK(clknet_leaf_15_clk_ref),
    .D(_0206_),
    .RESET_B(rst_n),
    .Q(\count_r[0] [8]));
 sky130_fd_sc_hd__dfrtp_1 _1757_ (.CLK(clknet_leaf_22_clk_ref),
    .D(_0201_),
    .RESET_B(rst_n),
    .Q(\count_r[0] [9]));
 sky130_fd_sc_hd__dfrtp_1 _1758_ (.CLK(clknet_leaf_24_clk_ref),
    .D(_0198_),
    .RESET_B(rst_n),
    .Q(\count_r[0] [10]));
 sky130_fd_sc_hd__dfrtp_1 _1759_ (.CLK(clknet_leaf_25_clk_ref),
    .D(_0197_),
    .RESET_B(rst_n),
    .Q(\count_r[0] [11]));
 sky130_fd_sc_hd__dfrtp_1 _1760_ (.CLK(clknet_leaf_33_clk_ref),
    .D(_0196_),
    .RESET_B(rst_n),
    .Q(\count_r[0] [12]));
 sky130_fd_sc_hd__dfrtp_1 _1761_ (.CLK(clknet_leaf_27_clk_ref),
    .D(_0195_),
    .RESET_B(rst_n),
    .Q(\count_r[0] [13]));
 sky130_fd_sc_hd__dfrtp_1 _1762_ (.CLK(clknet_leaf_33_clk_ref),
    .D(_0194_),
    .RESET_B(rst_n),
    .Q(\count_r[0] [14]));
 sky130_fd_sc_hd__dfrtp_1 _1763_ (.CLK(clknet_leaf_28_clk_ref),
    .D(_0193_),
    .RESET_B(rst_n),
    .Q(\count_r[0] [15]));
 sky130_fd_sc_hd__dfrtp_1 _1764_ (.CLK(clknet_leaf_35_clk_ref),
    .D(_0192_),
    .RESET_B(rst_n),
    .Q(\count_r[0] [16]));
 sky130_fd_sc_hd__dfrtp_1 _1765_ (.CLK(clknet_leaf_28_clk_ref),
    .D(_0191_),
    .RESET_B(rst_n),
    .Q(\count_r[0] [17]));
 sky130_fd_sc_hd__dfrtp_1 _1766_ (.CLK(clknet_leaf_27_clk_ref),
    .D(_0190_),
    .RESET_B(rst_n),
    .Q(\count_r[0] [18]));
 sky130_fd_sc_hd__dfrtp_1 _1767_ (.CLK(clknet_leaf_34_clk_ref),
    .D(_0189_),
    .RESET_B(rst_n),
    .Q(\count_r[0] [19]));
 sky130_fd_sc_hd__dfrtp_1 _1768_ (.CLK(clknet_leaf_29_clk_ref),
    .D(_0188_),
    .RESET_B(rst_n),
    .Q(\count_r[0] [20]));
 sky130_fd_sc_hd__dfrtp_1 _1769_ (.CLK(clknet_leaf_34_clk_ref),
    .D(_0187_),
    .RESET_B(rst_n),
    .Q(\count_r[0] [21]));
 sky130_fd_sc_hd__dfrtp_1 _1770_ (.CLK(clknet_leaf_31_clk_ref),
    .D(_0186_),
    .RESET_B(rst_n),
    .Q(\count_r[0] [22]));
 sky130_fd_sc_hd__dfrtp_1 _1771_ (.CLK(clknet_leaf_29_clk_ref),
    .D(_0211_),
    .RESET_B(rst_n),
    .Q(\count_r[0] [23]));
 sky130_fd_sc_hd__dfrtp_1 _1772_ (.CLK(clknet_leaf_30_clk_ref),
    .D(_0185_),
    .RESET_B(rst_n),
    .Q(\count_r[1] [0]));
 sky130_fd_sc_hd__dfrtp_1 _1773_ (.CLK(clknet_leaf_30_clk_ref),
    .D(_0184_),
    .RESET_B(rst_n),
    .Q(\count_r[1] [1]));
 sky130_fd_sc_hd__dfrtp_1 _1774_ (.CLK(clknet_leaf_31_clk_ref),
    .D(_0183_),
    .RESET_B(rst_n),
    .Q(\count_r[1] [2]));
 sky130_fd_sc_hd__dfrtp_1 _1775_ (.CLK(clknet_leaf_21_clk_ref),
    .D(_0182_),
    .RESET_B(rst_n),
    .Q(\count_r[1] [3]));
 sky130_fd_sc_hd__dfrtp_1 _1776_ (.CLK(clknet_leaf_23_clk_ref),
    .D(_0181_),
    .RESET_B(rst_n),
    .Q(\count_r[1] [4]));
 sky130_fd_sc_hd__dfrtp_1 _1777_ (.CLK(clknet_leaf_16_clk_ref),
    .D(_0180_),
    .RESET_B(rst_n),
    .Q(\count_r[1] [5]));
 sky130_fd_sc_hd__dfrtp_1 _1778_ (.CLK(clknet_leaf_21_clk_ref),
    .D(_0179_),
    .RESET_B(rst_n),
    .Q(\count_r[1] [6]));
 sky130_fd_sc_hd__dfrtp_1 _1779_ (.CLK(clknet_leaf_15_clk_ref),
    .D(_0178_),
    .RESET_B(rst_n),
    .Q(\count_r[1] [7]));
 sky130_fd_sc_hd__dfrtp_1 _1780_ (.CLK(clknet_leaf_3_clk_ref),
    .D(_0177_),
    .RESET_B(rst_n),
    .Q(\count_r[1] [8]));
 sky130_fd_sc_hd__dfrtp_1 _1781_ (.CLK(clknet_leaf_24_clk_ref),
    .D(_0176_),
    .RESET_B(rst_n),
    .Q(\count_r[1] [9]));
 sky130_fd_sc_hd__dfrtp_1 _1782_ (.CLK(clknet_leaf_25_clk_ref),
    .D(_0175_),
    .RESET_B(rst_n),
    .Q(\count_r[1] [10]));
 sky130_fd_sc_hd__dfrtp_1 _1783_ (.CLK(clknet_leaf_25_clk_ref),
    .D(_0174_),
    .RESET_B(rst_n),
    .Q(\count_r[1] [11]));
 sky130_fd_sc_hd__dfrtp_1 _1784_ (.CLK(clknet_leaf_29_clk_ref),
    .D(_0173_),
    .RESET_B(rst_n),
    .Q(\count_r[1] [12]));
 sky130_fd_sc_hd__dfrtp_1 _1785_ (.CLK(clknet_leaf_26_clk_ref),
    .D(_0172_),
    .RESET_B(rst_n),
    .Q(\count_r[1] [13]));
 sky130_fd_sc_hd__dfrtp_1 _1786_ (.CLK(clknet_leaf_33_clk_ref),
    .D(_0171_),
    .RESET_B(rst_n),
    .Q(\count_r[1] [14]));
 sky130_fd_sc_hd__dfrtp_1 _1787_ (.CLK(clknet_leaf_28_clk_ref),
    .D(_0170_),
    .RESET_B(rst_n),
    .Q(\count_r[1] [15]));
 sky130_fd_sc_hd__dfrtp_1 _1788_ (.CLK(clknet_leaf_35_clk_ref),
    .D(_0169_),
    .RESET_B(rst_n),
    .Q(\count_r[1] [16]));
 sky130_fd_sc_hd__dfrtp_1 _1789_ (.CLK(clknet_leaf_27_clk_ref),
    .D(_0168_),
    .RESET_B(rst_n),
    .Q(\count_r[1] [17]));
 sky130_fd_sc_hd__dfrtp_1 _1790_ (.CLK(clknet_leaf_26_clk_ref),
    .D(_0167_),
    .RESET_B(rst_n),
    .Q(\count_r[1] [18]));
 sky130_fd_sc_hd__dfrtp_1 _1791_ (.CLK(clknet_leaf_34_clk_ref),
    .D(_0166_),
    .RESET_B(rst_n),
    .Q(\count_r[1] [19]));
 sky130_fd_sc_hd__dfrtp_1 _1792_ (.CLK(clknet_leaf_29_clk_ref),
    .D(_0165_),
    .RESET_B(rst_n),
    .Q(\count_r[1] [20]));
 sky130_fd_sc_hd__dfrtp_1 _1793_ (.CLK(clknet_leaf_35_clk_ref),
    .D(_0164_),
    .RESET_B(rst_n),
    .Q(\count_r[1] [21]));
 sky130_fd_sc_hd__dfrtp_1 _1794_ (.CLK(clknet_leaf_32_clk_ref),
    .D(_0163_),
    .RESET_B(rst_n),
    .Q(\count_r[1] [22]));
 sky130_fd_sc_hd__dfrtp_1 _1795_ (.CLK(clknet_leaf_31_clk_ref),
    .D(_0212_),
    .RESET_B(rst_n),
    .Q(\count_r[1] [23]));
 sky130_fd_sc_hd__dfrtp_1 _1796_ (.CLK(clknet_leaf_1_clk_ref),
    .D(_0213_),
    .RESET_B(rst_n),
    .Q(done_r));
 sky130_fd_sc_hd__dfrtp_1 _1797_ (.CLK(clknet_leaf_14_clk_ref),
    .D(_0162_),
    .RESET_B(rst_n),
    .Q(ctrl_k[0]));
 sky130_fd_sc_hd__dfstp_2 _1798_ (.CLK(clknet_leaf_14_clk_ref),
    .D(_0161_),
    .SET_B(rst_n),
    .Q(ctrl_k[1]));
 sky130_fd_sc_hd__dfrtp_1 _1799_ (.CLK(clknet_leaf_4_clk_ref),
    .D(_0160_),
    .RESET_B(rst_n),
    .Q(ctrl_k[2]));
 sky130_fd_sc_hd__dfstp_2 _1800_ (.CLK(clknet_leaf_14_clk_ref),
    .D(_0159_),
    .SET_B(rst_n),
    .Q(ctrl_k[3]));
 sky130_fd_sc_hd__dfrtp_1 _1801_ (.CLK(clknet_leaf_3_clk_ref),
    .D(_0214_),
    .RESET_B(rst_n),
    .Q(ctrl_k[4]));
 sky130_fd_sc_hd__dfrtp_1 _1802_ (.CLK(clknet_leaf_2_clk_ref),
    .D(_0215_),
    .RESET_B(rst_n),
    .Q(ovf_r));
 sky130_fd_sc_hd__dfrtp_1 _1803_ (.CLK(clknet_leaf_7_clk_ref),
    .D(_0158_),
    .RESET_B(rst_n),
    .Q(\cal_r[1] [0]));
 sky130_fd_sc_hd__dfrtp_1 _1804_ (.CLK(clknet_leaf_7_clk_ref),
    .D(_0157_),
    .RESET_B(rst_n),
    .Q(\cal_r[1] [1]));
 sky130_fd_sc_hd__dfrtp_1 _1805_ (.CLK(clknet_leaf_3_clk_ref),
    .D(_0156_),
    .RESET_B(rst_n),
    .Q(\cal_r[1] [2]));
 sky130_fd_sc_hd__dfrtp_1 _1806_ (.CLK(clknet_leaf_11_clk_ref),
    .D(_0155_),
    .RESET_B(rst_n),
    .Q(\cal_r[1] [3]));
 sky130_fd_sc_hd__dfrtp_1 _1807_ (.CLK(clknet_leaf_12_clk_ref),
    .D(_0154_),
    .RESET_B(rst_n),
    .Q(\cal_r[1] [4]));
 sky130_fd_sc_hd__dfrtp_1 _1808_ (.CLK(clknet_leaf_12_clk_ref),
    .D(_0153_),
    .RESET_B(rst_n),
    .Q(\cal_r[1] [5]));
 sky130_fd_sc_hd__dfrtp_1 _1809_ (.CLK(clknet_leaf_14_clk_ref),
    .D(_0152_),
    .RESET_B(rst_n),
    .Q(\cal_r[1] [6]));
 sky130_fd_sc_hd__dfrtp_1 _1810_ (.CLK(clknet_leaf_13_clk_ref),
    .D(_0151_),
    .RESET_B(rst_n),
    .Q(\cal_r[1] [7]));
 sky130_fd_sc_hd__dfrtp_1 _1811_ (.CLK(clknet_leaf_4_clk_ref),
    .D(_0150_),
    .RESET_B(rst_n),
    .Q(\cal_r[1] [8]));
 sky130_fd_sc_hd__dfrtp_1 _1812_ (.CLK(clknet_leaf_10_clk_ref),
    .D(_0149_),
    .RESET_B(rst_n),
    .Q(\cal_r[1] [9]));
 sky130_fd_sc_hd__dfrtp_1 _1813_ (.CLK(clknet_leaf_0_clk_ref),
    .D(_0148_),
    .RESET_B(rst_n),
    .Q(\cal_r[1] [10]));
 sky130_fd_sc_hd__dfrtp_1 _1814_ (.CLK(clknet_leaf_6_clk_ref),
    .D(_0147_),
    .RESET_B(rst_n),
    .Q(\cal_r[1] [11]));
 sky130_fd_sc_hd__dfrtp_1 _1815_ (.CLK(clknet_leaf_9_clk_ref),
    .D(_0146_),
    .RESET_B(rst_n),
    .Q(\cal_r[1] [12]));
 sky130_fd_sc_hd__dfrtp_1 _1816_ (.CLK(clknet_leaf_35_clk_ref),
    .D(_0145_),
    .RESET_B(rst_n),
    .Q(\cal_r[1] [13]));
 sky130_fd_sc_hd__dfrtp_1 _1817_ (.CLK(clknet_leaf_36_clk_ref),
    .D(_0144_),
    .RESET_B(rst_n),
    .Q(\cal_r[1] [14]));
 sky130_fd_sc_hd__dfrtp_1 _1818_ (.CLK(clknet_leaf_0_clk_ref),
    .D(_0143_),
    .RESET_B(rst_n),
    .Q(\cal_r[1] [15]));
 sky130_fd_sc_hd__dfrtp_1 _1819_ (.CLK(clknet_leaf_38_clk_ref),
    .D(_0142_),
    .RESET_B(rst_n),
    .Q(\cal_r[1] [16]));
 sky130_fd_sc_hd__dfrtp_1 _1820_ (.CLK(clknet_leaf_38_clk_ref),
    .D(_0141_),
    .RESET_B(rst_n),
    .Q(\cal_r[1] [17]));
 sky130_fd_sc_hd__dfrtp_1 _1821_ (.CLK(clknet_leaf_36_clk_ref),
    .D(_0140_),
    .RESET_B(rst_n),
    .Q(\cal_r[1] [18]));
 sky130_fd_sc_hd__dfrtp_1 _1822_ (.CLK(clknet_leaf_37_clk_ref),
    .D(_0139_),
    .RESET_B(rst_n),
    .Q(\cal_r[1] [19]));
 sky130_fd_sc_hd__dfrtp_1 _1823_ (.CLK(clknet_leaf_6_clk_ref),
    .D(_0138_),
    .RESET_B(rst_n),
    .Q(\cal_r[1] [20]));
 sky130_fd_sc_hd__dfrtp_1 _1824_ (.CLK(clknet_leaf_37_clk_ref),
    .D(_0137_),
    .RESET_B(rst_n),
    .Q(\cal_r[1] [21]));
 sky130_fd_sc_hd__dfrtp_1 _1825_ (.CLK(clknet_leaf_8_clk_ref),
    .D(_0136_),
    .RESET_B(rst_n),
    .Q(\cal_r[1] [22]));
 sky130_fd_sc_hd__dfrtp_1 _1826_ (.CLK(clknet_leaf_9_clk_ref),
    .D(_0216_),
    .RESET_B(rst_n),
    .Q(\cal_r[1] [23]));
 sky130_fd_sc_hd__dfrtp_1 _1827_ (.CLK(clknet_leaf_30_clk_ref),
    .D(_0135_),
    .RESET_B(rst_n),
    .Q(\count_r[3] [0]));
 sky130_fd_sc_hd__dfrtp_1 _1828_ (.CLK(clknet_leaf_30_clk_ref),
    .D(_0134_),
    .RESET_B(rst_n),
    .Q(\count_r[3] [1]));
 sky130_fd_sc_hd__dfrtp_1 _1829_ (.CLK(clknet_leaf_2_clk_ref),
    .D(_0133_),
    .RESET_B(rst_n),
    .Q(\count_r[3] [2]));
 sky130_fd_sc_hd__dfrtp_1 _1830_ (.CLK(clknet_leaf_20_clk_ref),
    .D(_0132_),
    .RESET_B(rst_n),
    .Q(\count_r[3] [3]));
 sky130_fd_sc_hd__dfrtp_1 _1831_ (.CLK(clknet_leaf_21_clk_ref),
    .D(_0131_),
    .RESET_B(rst_n),
    .Q(\count_r[3] [4]));
 sky130_fd_sc_hd__dfrtp_1 _1832_ (.CLK(clknet_leaf_23_clk_ref),
    .D(_0130_),
    .RESET_B(rst_n),
    .Q(\count_r[3] [5]));
 sky130_fd_sc_hd__dfrtp_1 _1833_ (.CLK(clknet_leaf_21_clk_ref),
    .D(_0129_),
    .RESET_B(rst_n),
    .Q(\count_r[3] [6]));
 sky130_fd_sc_hd__dfrtp_1 _1834_ (.CLK(clknet_leaf_14_clk_ref),
    .D(_0128_),
    .RESET_B(rst_n),
    .Q(\count_r[3] [7]));
 sky130_fd_sc_hd__dfrtp_1 _1835_ (.CLK(clknet_leaf_30_clk_ref),
    .D(_0127_),
    .RESET_B(rst_n),
    .Q(\count_r[3] [8]));
 sky130_fd_sc_hd__dfrtp_1 _1836_ (.CLK(clknet_leaf_23_clk_ref),
    .D(_0126_),
    .RESET_B(rst_n),
    .Q(\count_r[3] [9]));
 sky130_fd_sc_hd__dfrtp_1 _1837_ (.CLK(clknet_leaf_24_clk_ref),
    .D(_0125_),
    .RESET_B(rst_n),
    .Q(\count_r[3] [10]));
 sky130_fd_sc_hd__dfrtp_1 _1838_ (.CLK(clknet_leaf_25_clk_ref),
    .D(_0124_),
    .RESET_B(rst_n),
    .Q(\count_r[3] [11]));
 sky130_fd_sc_hd__dfrtp_1 _1839_ (.CLK(clknet_leaf_28_clk_ref),
    .D(_0123_),
    .RESET_B(rst_n),
    .Q(\count_r[3] [12]));
 sky130_fd_sc_hd__dfrtp_1 _1840_ (.CLK(clknet_leaf_27_clk_ref),
    .D(_0122_),
    .RESET_B(rst_n),
    .Q(\count_r[3] [13]));
 sky130_fd_sc_hd__dfrtp_1 _1841_ (.CLK(clknet_leaf_34_clk_ref),
    .D(_0121_),
    .RESET_B(rst_n),
    .Q(\count_r[3] [14]));
 sky130_fd_sc_hd__dfrtp_1 _1842_ (.CLK(clknet_leaf_28_clk_ref),
    .D(_0120_),
    .RESET_B(rst_n),
    .Q(\count_r[3] [15]));
 sky130_fd_sc_hd__dfrtp_1 _1843_ (.CLK(clknet_leaf_32_clk_ref),
    .D(_0119_),
    .RESET_B(rst_n),
    .Q(\count_r[3] [16]));
 sky130_fd_sc_hd__dfrtp_1 _1844_ (.CLK(clknet_leaf_27_clk_ref),
    .D(_0118_),
    .RESET_B(rst_n),
    .Q(\count_r[3] [17]));
 sky130_fd_sc_hd__dfrtp_1 _1845_ (.CLK(clknet_leaf_26_clk_ref),
    .D(_0117_),
    .RESET_B(rst_n),
    .Q(\count_r[3] [18]));
 sky130_fd_sc_hd__dfrtp_1 _1846_ (.CLK(clknet_leaf_34_clk_ref),
    .D(_0116_),
    .RESET_B(rst_n),
    .Q(\count_r[3] [19]));
 sky130_fd_sc_hd__dfrtp_1 _1847_ (.CLK(clknet_leaf_28_clk_ref),
    .D(_0115_),
    .RESET_B(rst_n),
    .Q(\count_r[3] [20]));
 sky130_fd_sc_hd__dfrtp_1 _1848_ (.CLK(clknet_leaf_33_clk_ref),
    .D(_0114_),
    .RESET_B(rst_n),
    .Q(\count_r[3] [21]));
 sky130_fd_sc_hd__dfrtp_1 _1849_ (.CLK(clknet_leaf_2_clk_ref),
    .D(_0113_),
    .RESET_B(rst_n),
    .Q(\count_r[3] [22]));
 sky130_fd_sc_hd__dfrtp_1 _1850_ (.CLK(clknet_leaf_31_clk_ref),
    .D(_0217_),
    .RESET_B(rst_n),
    .Q(\count_r[3] [23]));
 sky130_fd_sc_hd__dfrtp_1 _1851_ (.CLK(clknet_leaf_18_clk_ref),
    .D(_0219_),
    .RESET_B(rst_n),
    .Q(gate_en));
 sky130_fd_sc_hd__dfrtp_1 _1852_ (.CLK(clknet_leaf_20_clk_ref),
    .D(_0112_),
    .RESET_B(rst_n),
    .Q(gate_cnt[0]));
 sky130_fd_sc_hd__dfrtp_1 _1853_ (.CLK(clknet_leaf_21_clk_ref),
    .D(_0111_),
    .RESET_B(rst_n),
    .Q(gate_cnt[1]));
 sky130_fd_sc_hd__dfrtp_1 _1854_ (.CLK(clknet_leaf_22_clk_ref),
    .D(_0110_),
    .RESET_B(rst_n),
    .Q(gate_cnt[2]));
 sky130_fd_sc_hd__dfrtp_1 _1855_ (.CLK(clknet_leaf_22_clk_ref),
    .D(_0109_),
    .RESET_B(rst_n),
    .Q(gate_cnt[3]));
 sky130_fd_sc_hd__dfrtp_1 _1856_ (.CLK(clknet_leaf_22_clk_ref),
    .D(_0108_),
    .RESET_B(rst_n),
    .Q(gate_cnt[4]));
 sky130_fd_sc_hd__dfrtp_1 _1857_ (.CLK(clknet_leaf_20_clk_ref),
    .D(_0107_),
    .RESET_B(rst_n),
    .Q(gate_cnt[5]));
 sky130_fd_sc_hd__dfrtp_1 _1858_ (.CLK(clknet_leaf_20_clk_ref),
    .D(_0106_),
    .RESET_B(rst_n),
    .Q(gate_cnt[6]));
 sky130_fd_sc_hd__dfrtp_1 _1859_ (.CLK(clknet_leaf_20_clk_ref),
    .D(_0105_),
    .RESET_B(rst_n),
    .Q(gate_cnt[7]));
 sky130_fd_sc_hd__dfrtp_1 _1860_ (.CLK(clknet_leaf_20_clk_ref),
    .D(_0104_),
    .RESET_B(rst_n),
    .Q(gate_cnt[8]));
 sky130_fd_sc_hd__dfrtp_1 _1861_ (.CLK(clknet_leaf_19_clk_ref),
    .D(_0103_),
    .RESET_B(rst_n),
    .Q(gate_cnt[9]));
 sky130_fd_sc_hd__dfrtp_1 _1862_ (.CLK(clknet_leaf_19_clk_ref),
    .D(_0102_),
    .RESET_B(rst_n),
    .Q(gate_cnt[10]));
 sky130_fd_sc_hd__dfrtp_1 _1863_ (.CLK(clknet_leaf_19_clk_ref),
    .D(_0101_),
    .RESET_B(rst_n),
    .Q(gate_cnt[11]));
 sky130_fd_sc_hd__dfrtp_1 _1864_ (.CLK(clknet_leaf_19_clk_ref),
    .D(_0100_),
    .RESET_B(rst_n),
    .Q(gate_cnt[12]));
 sky130_fd_sc_hd__dfrtp_1 _1865_ (.CLK(clknet_leaf_19_clk_ref),
    .D(_0099_),
    .RESET_B(rst_n),
    .Q(gate_cnt[13]));
 sky130_fd_sc_hd__dfrtp_1 _1866_ (.CLK(clknet_leaf_18_clk_ref),
    .D(_0098_),
    .RESET_B(rst_n),
    .Q(gate_cnt[14]));
 sky130_fd_sc_hd__dfrtp_1 _1867_ (.CLK(clknet_leaf_19_clk_ref),
    .D(_0097_),
    .RESET_B(rst_n),
    .Q(gate_cnt[15]));
 sky130_fd_sc_hd__dfrtp_1 _1868_ (.CLK(clknet_leaf_18_clk_ref),
    .D(_0096_),
    .RESET_B(rst_n),
    .Q(gate_cnt[16]));
 sky130_fd_sc_hd__dfrtp_1 _1869_ (.CLK(clknet_leaf_18_clk_ref),
    .D(_0095_),
    .RESET_B(rst_n),
    .Q(gate_cnt[17]));
 sky130_fd_sc_hd__dfrtp_1 _1870_ (.CLK(clknet_leaf_18_clk_ref),
    .D(_0094_),
    .RESET_B(rst_n),
    .Q(gate_cnt[18]));
 sky130_fd_sc_hd__dfrtp_1 _1871_ (.CLK(clknet_leaf_18_clk_ref),
    .D(_0093_),
    .RESET_B(rst_n),
    .Q(gate_cnt[19]));
 sky130_fd_sc_hd__dfrtp_1 _1872_ (.CLK(clknet_leaf_17_clk_ref),
    .D(_0092_),
    .RESET_B(rst_n),
    .Q(gate_cnt[20]));
 sky130_fd_sc_hd__dfrtp_1 _1873_ (.CLK(clknet_leaf_18_clk_ref),
    .D(_0091_),
    .RESET_B(rst_n),
    .Q(gate_cnt[21]));
 sky130_fd_sc_hd__dfrtp_1 _1874_ (.CLK(clknet_leaf_17_clk_ref),
    .D(_0090_),
    .RESET_B(rst_n),
    .Q(gate_cnt[22]));
 sky130_fd_sc_hd__dfrtp_1 _1875_ (.CLK(clknet_leaf_17_clk_ref),
    .D(_0089_),
    .RESET_B(rst_n),
    .Q(gate_cnt[23]));
 sky130_fd_sc_hd__dfrtp_1 _1876_ (.CLK(clknet_leaf_17_clk_ref),
    .D(_0088_),
    .RESET_B(rst_n),
    .Q(gate_cnt[24]));
 sky130_fd_sc_hd__dfrtp_1 _1877_ (.CLK(clknet_leaf_16_clk_ref),
    .D(_0087_),
    .RESET_B(rst_n),
    .Q(gate_cnt[25]));
 sky130_fd_sc_hd__dfrtp_1 _1878_ (.CLK(clknet_leaf_17_clk_ref),
    .D(_0086_),
    .RESET_B(rst_n),
    .Q(gate_cnt[26]));
 sky130_fd_sc_hd__dfrtp_1 _1879_ (.CLK(clknet_leaf_17_clk_ref),
    .D(_0085_),
    .RESET_B(rst_n),
    .Q(gate_cnt[27]));
 sky130_fd_sc_hd__dfrtp_1 _1880_ (.CLK(clknet_leaf_16_clk_ref),
    .D(_0084_),
    .RESET_B(rst_n),
    .Q(gate_cnt[28]));
 sky130_fd_sc_hd__dfrtp_1 _1881_ (.CLK(clknet_leaf_12_clk_ref),
    .D(_0037_),
    .RESET_B(rst_n),
    .Q(gate_cnt[29]));
 sky130_fd_sc_hd__dfrtp_1 _1882_ (.CLK(clknet_leaf_12_clk_ref),
    .D(_0036_),
    .RESET_B(rst_n),
    .Q(gate_cnt[30]));
 sky130_fd_sc_hd__dfrtp_1 _1883_ (.CLK(clknet_leaf_16_clk_ref),
    .D(_0270_),
    .RESET_B(rst_n),
    .Q(gate_cnt[31]));
 sky130_fd_sc_hd__dfrtp_1 _1884_ (.CLK(clknet_leaf_16_clk_ref),
    .D(start_ok),
    .RESET_B(rst_n),
    .Q(start_pending));
 sky130_fd_sc_hd__dfrtp_1 _1885_ (.CLK(clknet_leaf_1_clk_ref),
    .D(tog_o),
    .RESET_B(rst_n),
    .Q(tog_s1));
 sky130_fd_sc_hd__dfrtp_1 _1886_ (.CLK(clknet_leaf_1_clk_ref),
    .D(tog_s1),
    .RESET_B(rst_n),
    .Q(tog_s2));
 sky130_fd_sc_hd__dfrtp_1 _1887_ (.CLK(clknet_leaf_1_clk_ref),
    .D(tog_s2),
    .RESET_B(rst_n),
    .Q(tog_s3));
 sky130_fd_sc_hd__buf_4 clkbuf_0_clk_ref (.A(clk_ref),
    .X(clknet_0_clk_ref));
 sky130_fd_sc_hd__buf_4 clkbuf_2_0__f_clk_ref (.A(clknet_0_clk_ref),
    .X(clknet_2_0__leaf_clk_ref));
 sky130_fd_sc_hd__buf_4 clkbuf_2_1__f_clk_ref (.A(clknet_0_clk_ref),
    .X(clknet_2_1__leaf_clk_ref));
 sky130_fd_sc_hd__buf_4 clkbuf_2_2__f_clk_ref (.A(clknet_0_clk_ref),
    .X(clknet_2_2__leaf_clk_ref));
 sky130_fd_sc_hd__buf_4 clkbuf_2_3__f_clk_ref (.A(clknet_0_clk_ref),
    .X(clknet_2_3__leaf_clk_ref));
 sky130_fd_sc_hd__buf_4 clkbuf_leaf_0_clk_ref (.A(clknet_2_0__leaf_clk_ref),
    .X(clknet_leaf_0_clk_ref));
 sky130_fd_sc_hd__buf_4 clkbuf_leaf_10_clk_ref (.A(clknet_2_2__leaf_clk_ref),
    .X(clknet_leaf_10_clk_ref));
 sky130_fd_sc_hd__buf_4 clkbuf_leaf_11_clk_ref (.A(clknet_2_2__leaf_clk_ref),
    .X(clknet_leaf_11_clk_ref));
 sky130_fd_sc_hd__buf_4 clkbuf_leaf_12_clk_ref (.A(clknet_2_2__leaf_clk_ref),
    .X(clknet_leaf_12_clk_ref));
 sky130_fd_sc_hd__buf_4 clkbuf_leaf_13_clk_ref (.A(clknet_2_2__leaf_clk_ref),
    .X(clknet_leaf_13_clk_ref));
 sky130_fd_sc_hd__buf_4 clkbuf_leaf_14_clk_ref (.A(clknet_2_3__leaf_clk_ref),
    .X(clknet_leaf_14_clk_ref));
 sky130_fd_sc_hd__buf_4 clkbuf_leaf_15_clk_ref (.A(clknet_2_3__leaf_clk_ref),
    .X(clknet_leaf_15_clk_ref));
 sky130_fd_sc_hd__buf_4 clkbuf_leaf_16_clk_ref (.A(clknet_2_3__leaf_clk_ref),
    .X(clknet_leaf_16_clk_ref));
 sky130_fd_sc_hd__buf_4 clkbuf_leaf_17_clk_ref (.A(clknet_2_3__leaf_clk_ref),
    .X(clknet_leaf_17_clk_ref));
 sky130_fd_sc_hd__buf_4 clkbuf_leaf_18_clk_ref (.A(clknet_2_3__leaf_clk_ref),
    .X(clknet_leaf_18_clk_ref));
 sky130_fd_sc_hd__buf_4 clkbuf_leaf_19_clk_ref (.A(clknet_2_3__leaf_clk_ref),
    .X(clknet_leaf_19_clk_ref));
 sky130_fd_sc_hd__buf_4 clkbuf_leaf_1_clk_ref (.A(clknet_2_0__leaf_clk_ref),
    .X(clknet_leaf_1_clk_ref));
 sky130_fd_sc_hd__buf_4 clkbuf_leaf_20_clk_ref (.A(clknet_2_3__leaf_clk_ref),
    .X(clknet_leaf_20_clk_ref));
 sky130_fd_sc_hd__buf_4 clkbuf_leaf_21_clk_ref (.A(clknet_2_3__leaf_clk_ref),
    .X(clknet_leaf_21_clk_ref));
 sky130_fd_sc_hd__buf_4 clkbuf_leaf_22_clk_ref (.A(clknet_2_3__leaf_clk_ref),
    .X(clknet_leaf_22_clk_ref));
 sky130_fd_sc_hd__buf_4 clkbuf_leaf_23_clk_ref (.A(clknet_2_3__leaf_clk_ref),
    .X(clknet_leaf_23_clk_ref));
 sky130_fd_sc_hd__buf_4 clkbuf_leaf_24_clk_ref (.A(clknet_2_1__leaf_clk_ref),
    .X(clknet_leaf_24_clk_ref));
 sky130_fd_sc_hd__buf_4 clkbuf_leaf_25_clk_ref (.A(clknet_2_1__leaf_clk_ref),
    .X(clknet_leaf_25_clk_ref));
 sky130_fd_sc_hd__buf_4 clkbuf_leaf_26_clk_ref (.A(clknet_2_1__leaf_clk_ref),
    .X(clknet_leaf_26_clk_ref));
 sky130_fd_sc_hd__buf_4 clkbuf_leaf_27_clk_ref (.A(clknet_2_1__leaf_clk_ref),
    .X(clknet_leaf_27_clk_ref));
 sky130_fd_sc_hd__buf_4 clkbuf_leaf_28_clk_ref (.A(clknet_2_1__leaf_clk_ref),
    .X(clknet_leaf_28_clk_ref));
 sky130_fd_sc_hd__buf_4 clkbuf_leaf_29_clk_ref (.A(clknet_2_1__leaf_clk_ref),
    .X(clknet_leaf_29_clk_ref));
 sky130_fd_sc_hd__buf_4 clkbuf_leaf_2_clk_ref (.A(clknet_2_0__leaf_clk_ref),
    .X(clknet_leaf_2_clk_ref));
 sky130_fd_sc_hd__buf_4 clkbuf_leaf_30_clk_ref (.A(clknet_2_1__leaf_clk_ref),
    .X(clknet_leaf_30_clk_ref));
 sky130_fd_sc_hd__buf_4 clkbuf_leaf_31_clk_ref (.A(clknet_2_1__leaf_clk_ref),
    .X(clknet_leaf_31_clk_ref));
 sky130_fd_sc_hd__buf_4 clkbuf_leaf_32_clk_ref (.A(clknet_2_0__leaf_clk_ref),
    .X(clknet_leaf_32_clk_ref));
 sky130_fd_sc_hd__buf_4 clkbuf_leaf_33_clk_ref (.A(clknet_2_1__leaf_clk_ref),
    .X(clknet_leaf_33_clk_ref));
 sky130_fd_sc_hd__buf_4 clkbuf_leaf_34_clk_ref (.A(clknet_2_0__leaf_clk_ref),
    .X(clknet_leaf_34_clk_ref));
 sky130_fd_sc_hd__buf_4 clkbuf_leaf_35_clk_ref (.A(clknet_2_0__leaf_clk_ref),
    .X(clknet_leaf_35_clk_ref));
 sky130_fd_sc_hd__buf_4 clkbuf_leaf_36_clk_ref (.A(clknet_2_0__leaf_clk_ref),
    .X(clknet_leaf_36_clk_ref));
 sky130_fd_sc_hd__buf_4 clkbuf_leaf_37_clk_ref (.A(clknet_2_0__leaf_clk_ref),
    .X(clknet_leaf_37_clk_ref));
 sky130_fd_sc_hd__buf_4 clkbuf_leaf_38_clk_ref (.A(clknet_2_0__leaf_clk_ref),
    .X(clknet_leaf_38_clk_ref));
 sky130_fd_sc_hd__buf_4 clkbuf_leaf_39_clk_ref (.A(clknet_2_0__leaf_clk_ref),
    .X(clknet_leaf_39_clk_ref));
 sky130_fd_sc_hd__buf_4 clkbuf_leaf_3_clk_ref (.A(clknet_2_0__leaf_clk_ref),
    .X(clknet_leaf_3_clk_ref));
 sky130_fd_sc_hd__buf_4 clkbuf_leaf_4_clk_ref (.A(clknet_2_2__leaf_clk_ref),
    .X(clknet_leaf_4_clk_ref));
 sky130_fd_sc_hd__buf_4 clkbuf_leaf_5_clk_ref (.A(clknet_2_2__leaf_clk_ref),
    .X(clknet_leaf_5_clk_ref));
 sky130_fd_sc_hd__buf_4 clkbuf_leaf_6_clk_ref (.A(clknet_2_2__leaf_clk_ref),
    .X(clknet_leaf_6_clk_ref));
 sky130_fd_sc_hd__buf_4 clkbuf_leaf_7_clk_ref (.A(clknet_2_2__leaf_clk_ref),
    .X(clknet_leaf_7_clk_ref));
 sky130_fd_sc_hd__buf_4 clkbuf_leaf_8_clk_ref (.A(clknet_2_2__leaf_clk_ref),
    .X(clknet_leaf_8_clk_ref));
 sky130_fd_sc_hd__buf_4 clkbuf_leaf_9_clk_ref (.A(clknet_2_2__leaf_clk_ref),
    .X(clknet_leaf_9_clk_ref));
 sky130_fd_sc_hd__clkinvlp_2 clkload0 (.A(clknet_2_1__leaf_clk_ref));
 sky130_fd_sc_hd__buf_4 clkload1 (.A(clknet_2_2__leaf_clk_ref));
 sky130_fd_sc_hd__clkinv_1 clkload10 (.A(clknet_leaf_27_clk_ref));
 sky130_fd_sc_hd__clkinv_1 clkload11 (.A(clknet_leaf_29_clk_ref));
 sky130_fd_sc_hd__inv_1 clkload12 (.A(clknet_leaf_30_clk_ref));
 sky130_fd_sc_hd__inv_1 clkload13 (.A(clknet_leaf_31_clk_ref));
 sky130_fd_sc_hd__clkinv_1 clkload14 (.A(clknet_leaf_33_clk_ref));
 sky130_fd_sc_hd__inv_1 clkload15 (.A(clknet_leaf_4_clk_ref));
 sky130_fd_sc_hd__inv_1 clkload16 (.A(clknet_leaf_5_clk_ref));
 sky130_fd_sc_hd__inv_1 clkload17 (.A(clknet_leaf_6_clk_ref));
 sky130_fd_sc_hd__inv_1 clkload18 (.A(clknet_leaf_7_clk_ref));
 sky130_fd_sc_hd__inv_1 clkload19 (.A(clknet_leaf_8_clk_ref));
 sky130_fd_sc_hd__buf_4 clkload2 (.A(clknet_2_3__leaf_clk_ref));
 sky130_fd_sc_hd__inv_1 clkload20 (.A(clknet_leaf_9_clk_ref));
 sky130_fd_sc_hd__inv_1 clkload21 (.A(clknet_leaf_10_clk_ref));
 sky130_fd_sc_hd__inv_1 clkload22 (.A(clknet_leaf_11_clk_ref));
 sky130_fd_sc_hd__inv_1 clkload23 (.A(clknet_leaf_13_clk_ref));
 sky130_fd_sc_hd__inv_1 clkload24 (.A(clknet_leaf_15_clk_ref));
 sky130_fd_sc_hd__clkinv_1 clkload25 (.A(clknet_leaf_16_clk_ref));
 sky130_fd_sc_hd__clkinv_1 clkload26 (.A(clknet_leaf_17_clk_ref));
 sky130_fd_sc_hd__inv_1 clkload27 (.A(clknet_leaf_18_clk_ref));
 sky130_fd_sc_hd__clkinv_1 clkload28 (.A(clknet_leaf_19_clk_ref));
 sky130_fd_sc_hd__inv_1 clkload29 (.A(clknet_leaf_20_clk_ref));
 sky130_fd_sc_hd__inv_1 clkload3 (.A(clknet_leaf_3_clk_ref));
 sky130_fd_sc_hd__inv_1 clkload30 (.A(clknet_leaf_21_clk_ref));
 sky130_fd_sc_hd__inv_1 clkload31 (.A(clknet_leaf_22_clk_ref));
 sky130_fd_sc_hd__inv_1 clkload32 (.A(clknet_leaf_23_clk_ref));
 sky130_fd_sc_hd__inv_1 clkload4 (.A(clknet_leaf_32_clk_ref));
 sky130_fd_sc_hd__inv_1 clkload5 (.A(clknet_leaf_36_clk_ref));
 sky130_fd_sc_hd__bufinv_16 clkload6 (.A(clknet_leaf_39_clk_ref));
 sky130_fd_sc_hd__clkinv_1 clkload7 (.A(clknet_leaf_24_clk_ref));
 sky130_fd_sc_hd__clkinv_1 clkload8 (.A(clknet_leaf_25_clk_ref));
 sky130_fd_sc_hd__inv_1 clkload9 (.A(clknet_leaf_26_clk_ref));
 sky130_fd_sc_hd__buf_4 place10 (.A(_0531_),
    .X(net10));
 sky130_fd_sc_hd__buf_4 place11 (.A(_0528_),
    .X(net11));
 sky130_fd_sc_hd__buf_4 place12 (.A(_0522_),
    .X(net12));
 sky130_fd_sc_hd__buf_4 place13 (.A(_0553_),
    .X(net13));
 sky130_fd_sc_hd__buf_4 place14 (.A(_0551_),
    .X(net14));
 sky130_fd_sc_hd__buf_4 place15 (.A(_0551_),
    .X(net15));
 sky130_fd_sc_hd__buf_4 place16 (.A(_0533_),
    .X(net16));
 sky130_fd_sc_hd__buf_4 place8 (.A(_0394_),
    .X(net8));
 sky130_fd_sc_hd__buf_4 place9 (.A(_0531_),
    .X(net9));
 sky130_fd_sc_hd__and3_1 \u_cnt/_107_  (.A(cnt_o[1]),
    .B(cnt_o[0]),
    .C(cnt_o[2]),
    .X(\u_cnt/_068_ ));
 sky130_fd_sc_hd__inv_1 \u_cnt/_108_  (.A(cnt_o[11]),
    .Y(\u_cnt/_069_ ));
 sky130_fd_sc_hd__inv_1 \u_cnt/_109_  (.A(cnt_o[12]),
    .Y(\u_cnt/_070_ ));
 sky130_fd_sc_hd__inv_1 \u_cnt/_110_  (.A(cnt_o[6]),
    .Y(\u_cnt/_071_ ));
 sky130_fd_sc_hd__inv_1 \u_cnt/_111_  (.A(cnt_o[7]),
    .Y(\u_cnt/_072_ ));
 sky130_fd_sc_hd__nand3_2 \u_cnt/_112_  (.A(cnt_o[1]),
    .B(cnt_o[0]),
    .C(cnt_o[2]),
    .Y(\u_cnt/_073_ ));
 sky130_fd_sc_hd__nand3_1 \u_cnt/_113_  (.A(cnt_o[3]),
    .B(cnt_o[4]),
    .C(cnt_o[5]),
    .Y(\u_cnt/_074_ ));
 sky130_fd_sc_hd__nor4_4 \u_cnt/_114_  (.A(\u_cnt/_071_ ),
    .B(\u_cnt/_072_ ),
    .C(\u_cnt/_073_ ),
    .D(\u_cnt/_074_ ),
    .Y(\u_cnt/_075_ ));
 sky130_fd_sc_hd__nand4_2 \u_cnt/_115_  (.A(cnt_o[8]),
    .B(cnt_o[9]),
    .C(cnt_o[10]),
    .D(\u_cnt/_075_ ),
    .Y(\u_cnt/_076_ ));
 sky130_fd_sc_hd__nand4_1 \u_cnt/_116_  (.A(cnt_o[13]),
    .B(cnt_o[14]),
    .C(cnt_o[15]),
    .D(cnt_o[16]),
    .Y(\u_cnt/_077_ ));
 sky130_fd_sc_hd__nor4_4 \u_cnt/_117_  (.A(\u_cnt/_069_ ),
    .B(\u_cnt/_070_ ),
    .C(\u_cnt/_076_ ),
    .D(\u_cnt/_077_ ),
    .Y(\u_cnt/_078_ ));
 sky130_fd_sc_hd__and4_4 \u_cnt/_118_  (.A(cnt_o[17]),
    .B(cnt_o[18]),
    .C(cnt_o[19]),
    .D(\u_cnt/_078_ ),
    .X(\u_cnt/_079_ ));
 sky130_fd_sc_hd__inv_1 \u_cnt/_119_  (.A(cnt_o[21]),
    .Y(\u_cnt/_080_ ));
 sky130_fd_sc_hd__inv_1 \u_cnt/_120_  (.A(cnt_o[22]),
    .Y(\u_cnt/_081_ ));
 sky130_fd_sc_hd__nor2_1 \u_cnt/_121_  (.A(\u_cnt/_080_ ),
    .B(\u_cnt/_081_ ),
    .Y(\u_cnt/_082_ ));
 sky130_fd_sc_hd__inv_1 \u_cnt/_122_  (.A(\u_cnt/gate_s2 ),
    .Y(\u_cnt/_083_ ));
 sky130_fd_sc_hd__a41oi_2 \u_cnt/_123_  (.A1(cnt_o[20]),
    .A2(cnt_o[23]),
    .A3(\u_cnt/_079_ ),
    .A4(\u_cnt/_082_ ),
    .B1(\u_cnt/_083_ ),
    .Y(\u_cnt/_084_ ));
 sky130_fd_sc_hd__and3_4 \u_cnt/_125_  (.A(cnt_o[3]),
    .B(\u_cnt/_068_ ),
    .C(\u_cnt/_084_ ),
    .X(\u_cnt/_086_ ));
 sky130_fd_sc_hd__nor2_1 \u_cnt/_127_  (.A(\u_cnt/running ),
    .B(\u_cnt/_083_ ),
    .Y(\u_cnt/_088_ ));
 sky130_fd_sc_hd__a41oi_2 \u_cnt/_129_  (.A1(cnt_o[3]),
    .A2(cnt_o[4]),
    .A3(\u_cnt/_068_ ),
    .A4(\u_cnt/_084_ ),
    .B1(\u_cnt/_088_ ),
    .Y(\u_cnt/_090_ ));
 sky130_fd_sc_hd__o21a_1 \u_cnt/_130_  (.A1(cnt_o[4]),
    .A2(\u_cnt/_086_ ),
    .B1(\u_cnt/_090_ ),
    .X(\u_cnt/_000_ ));
 sky130_fd_sc_hd__a21oi_1 \u_cnt/_133_  (.A1(\u_cnt/_068_ ),
    .A2(\u_cnt/_084_ ),
    .B1(cnt_o[3]),
    .Y(\u_cnt/_093_ ));
 sky130_fd_sc_hd__nor3_2 \u_cnt/_134_  (.A(\u_cnt/_088_ ),
    .B(\u_cnt/_086_ ),
    .C(\u_cnt/_093_ ),
    .Y(\u_cnt/_001_ ));
 sky130_fd_sc_hd__a31oi_1 \u_cnt/_135_  (.A1(cnt_o[1]),
    .A2(cnt_o[0]),
    .A3(\u_cnt/_084_ ),
    .B1(cnt_o[2]),
    .Y(\u_cnt/_094_ ));
 sky130_fd_sc_hd__a211oi_1 \u_cnt/_136_  (.A1(\u_cnt/_068_ ),
    .A2(\u_cnt/_084_ ),
    .B1(\u_cnt/_094_ ),
    .C1(\u_cnt/_088_ ),
    .Y(\u_cnt/_002_ ));
 sky130_fd_sc_hd__nand2b_1 \u_cnt/_137_  (.A_N(\u_cnt/running ),
    .B(\u_cnt/gate_s2 ),
    .Y(\u_cnt/_095_ ));
 sky130_fd_sc_hd__a41o_1 \u_cnt/_138_  (.A1(cnt_o[20]),
    .A2(cnt_o[23]),
    .A3(\u_cnt/_079_ ),
    .A4(\u_cnt/_082_ ),
    .B1(\u_cnt/_083_ ),
    .X(\u_cnt/_096_ ));
 sky130_fd_sc_hd__a21boi_0 \u_cnt/_139_  (.A1(\u_cnt/_095_ ),
    .A2(\u_cnt/_096_ ),
    .B1_N(cnt_o[0]),
    .Y(\u_cnt/_097_ ));
 sky130_fd_sc_hd__a31oi_1 \u_cnt/_141_  (.A1(cnt_o[1]),
    .A2(cnt_o[0]),
    .A3(\u_cnt/_084_ ),
    .B1(\u_cnt/_088_ ),
    .Y(\u_cnt/_099_ ));
 sky130_fd_sc_hd__o21a_1 \u_cnt/_142_  (.A1(cnt_o[1]),
    .A2(\u_cnt/_097_ ),
    .B1(\u_cnt/_099_ ),
    .X(\u_cnt/_003_ ));
 sky130_fd_sc_hd__xnor2_1 \u_cnt/_143_  (.A(cnt_o[0]),
    .B(\u_cnt/_084_ ),
    .Y(\u_cnt/_100_ ));
 sky130_fd_sc_hd__nand2_1 \u_cnt/_144_  (.A(\u_cnt/_095_ ),
    .B(\u_cnt/_100_ ),
    .Y(\u_cnt/_004_ ));
 sky130_fd_sc_hd__and2_1 \u_cnt/_145_  (.A(cnt_o[20]),
    .B(\u_cnt/_079_ ),
    .X(\u_cnt/_101_ ));
 sky130_fd_sc_hd__o211ai_1 \u_cnt/_146_  (.A1(\u_cnt/_088_ ),
    .A2(\u_cnt/_084_ ),
    .B1(\u_cnt/_101_ ),
    .C1(cnt_o[21]),
    .Y(\u_cnt/_102_ ));
 sky130_fd_sc_hd__nand4_1 \u_cnt/_147_  (.A(cnt_o[20]),
    .B(\u_cnt/gate_s2 ),
    .C(\u_cnt/_079_ ),
    .D(\u_cnt/_082_ ),
    .Y(\u_cnt/_103_ ));
 sky130_fd_sc_hd__o21ai_0 \u_cnt/_148_  (.A1(cnt_o[23]),
    .A2(\u_cnt/_103_ ),
    .B1(\u_cnt/_095_ ),
    .Y(\u_cnt/_104_ ));
 sky130_fd_sc_hd__a21oi_1 \u_cnt/_149_  (.A1(\u_cnt/_081_ ),
    .A2(\u_cnt/_102_ ),
    .B1(\u_cnt/_104_ ),
    .Y(\u_cnt/_005_ ));
 sky130_fd_sc_hd__o21ai_0 \u_cnt/_150_  (.A1(\u_cnt/_088_ ),
    .A2(\u_cnt/_084_ ),
    .B1(\u_cnt/_101_ ),
    .Y(\u_cnt/_105_ ));
 sky130_fd_sc_hd__a31o_1 \u_cnt/_151_  (.A1(cnt_o[21]),
    .A2(\u_cnt/_101_ ),
    .A3(\u_cnt/_084_ ),
    .B1(\u_cnt/_088_ ),
    .X(\u_cnt/_106_ ));
 sky130_fd_sc_hd__a21oi_1 \u_cnt/_152_  (.A1(\u_cnt/_080_ ),
    .A2(\u_cnt/_105_ ),
    .B1(\u_cnt/_106_ ),
    .Y(\u_cnt/_006_ ));
 sky130_fd_sc_hd__a21o_1 \u_cnt/_153_  (.A1(\u_cnt/_079_ ),
    .A2(\u_cnt/_084_ ),
    .B1(\u_cnt/_088_ ),
    .X(\u_cnt/_026_ ));
 sky130_fd_sc_hd__a31oi_1 \u_cnt/_154_  (.A1(\u_cnt/running ),
    .A2(\u_cnt/_079_ ),
    .A3(\u_cnt/_084_ ),
    .B1(cnt_o[20]),
    .Y(\u_cnt/_027_ ));
 sky130_fd_sc_hd__a21oi_1 \u_cnt/_155_  (.A1(cnt_o[20]),
    .A2(\u_cnt/_026_ ),
    .B1(\u_cnt/_027_ ),
    .Y(\u_cnt/_007_ ));
 sky130_fd_sc_hd__inv_1 \u_cnt/_156_  (.A(cnt_o[19]),
    .Y(\u_cnt/_028_ ));
 sky130_fd_sc_hd__o2111ai_1 \u_cnt/_157_  (.A1(\u_cnt/_088_ ),
    .A2(\u_cnt/_084_ ),
    .B1(\u_cnt/_078_ ),
    .C1(cnt_o[17]),
    .D1(cnt_o[18]),
    .Y(\u_cnt/_029_ ));
 sky130_fd_sc_hd__a21oi_1 \u_cnt/_158_  (.A1(\u_cnt/_028_ ),
    .A2(\u_cnt/_029_ ),
    .B1(\u_cnt/_026_ ),
    .Y(\u_cnt/_008_ ));
 sky130_fd_sc_hd__nand2_1 \u_cnt/_159_  (.A(cnt_o[17]),
    .B(\u_cnt/_078_ ),
    .Y(\u_cnt/_030_ ));
 sky130_fd_sc_hd__o21ai_0 \u_cnt/_160_  (.A1(\u_cnt/_030_ ),
    .A2(\u_cnt/_096_ ),
    .B1(\u_cnt/_095_ ),
    .Y(\u_cnt/_031_ ));
 sky130_fd_sc_hd__nand2b_1 \u_cnt/_161_  (.A_N(cnt_o[18]),
    .B(\u_cnt/running ),
    .Y(\u_cnt/_032_ ));
 sky130_fd_sc_hd__a31oi_1 \u_cnt/_162_  (.A1(cnt_o[17]),
    .A2(\u_cnt/_078_ ),
    .A3(\u_cnt/_084_ ),
    .B1(cnt_o[18]),
    .Y(\u_cnt/_033_ ));
 sky130_fd_sc_hd__a21oi_1 \u_cnt/_163_  (.A1(\u_cnt/_031_ ),
    .A2(\u_cnt/_032_ ),
    .B1(\u_cnt/_033_ ),
    .Y(\u_cnt/_009_ ));
 sky130_fd_sc_hd__inv_1 \u_cnt/_164_  (.A(cnt_o[17]),
    .Y(\u_cnt/_034_ ));
 sky130_fd_sc_hd__o21ai_0 \u_cnt/_165_  (.A1(\u_cnt/_088_ ),
    .A2(\u_cnt/_084_ ),
    .B1(\u_cnt/_078_ ),
    .Y(\u_cnt/_035_ ));
 sky130_fd_sc_hd__a21oi_1 \u_cnt/_166_  (.A1(\u_cnt/_034_ ),
    .A2(\u_cnt/_035_ ),
    .B1(\u_cnt/_031_ ),
    .Y(\u_cnt/_010_ ));
 sky130_fd_sc_hd__nor3_1 \u_cnt/_167_  (.A(\u_cnt/_069_ ),
    .B(\u_cnt/_070_ ),
    .C(\u_cnt/_076_ ),
    .Y(\u_cnt/_036_ ));
 sky130_fd_sc_hd__and3_1 \u_cnt/_168_  (.A(cnt_o[13]),
    .B(cnt_o[14]),
    .C(\u_cnt/_036_ ),
    .X(\u_cnt/_037_ ));
 sky130_fd_sc_hd__and3_4 \u_cnt/_169_  (.A(cnt_o[15]),
    .B(\u_cnt/_037_ ),
    .C(\u_cnt/_084_ ),
    .X(\u_cnt/_038_ ));
 sky130_fd_sc_hd__a21oi_1 \u_cnt/_170_  (.A1(\u_cnt/_078_ ),
    .A2(\u_cnt/_084_ ),
    .B1(\u_cnt/_088_ ),
    .Y(\u_cnt/_039_ ));
 sky130_fd_sc_hd__o21a_1 \u_cnt/_171_  (.A1(cnt_o[16]),
    .A2(\u_cnt/_038_ ),
    .B1(\u_cnt/_039_ ),
    .X(\u_cnt/_011_ ));
 sky130_fd_sc_hd__a41oi_1 \u_cnt/_172_  (.A1(cnt_o[13]),
    .A2(cnt_o[14]),
    .A3(\u_cnt/_036_ ),
    .A4(\u_cnt/_084_ ),
    .B1(cnt_o[15]),
    .Y(\u_cnt/_040_ ));
 sky130_fd_sc_hd__nor3_2 \u_cnt/_173_  (.A(\u_cnt/_088_ ),
    .B(\u_cnt/_038_ ),
    .C(\u_cnt/_040_ ),
    .Y(\u_cnt/_012_ ));
 sky130_fd_sc_hd__nand2_1 \u_cnt/_174_  (.A(\u_cnt/running ),
    .B(\u_cnt/_083_ ),
    .Y(\u_cnt/_041_ ));
 sky130_fd_sc_hd__xnor2_1 \u_cnt/_175_  (.A(tog_o),
    .B(\u_cnt/_041_ ),
    .Y(\u_cnt/_013_ ));
 sky130_fd_sc_hd__and3_4 \u_cnt/_176_  (.A(cnt_o[13]),
    .B(\u_cnt/_036_ ),
    .C(\u_cnt/_084_ ),
    .X(\u_cnt/_042_ ));
 sky130_fd_sc_hd__a21oi_1 \u_cnt/_177_  (.A1(\u_cnt/_037_ ),
    .A2(\u_cnt/_084_ ),
    .B1(\u_cnt/_088_ ),
    .Y(\u_cnt/_043_ ));
 sky130_fd_sc_hd__o21a_1 \u_cnt/_178_  (.A1(cnt_o[14]),
    .A2(\u_cnt/_042_ ),
    .B1(\u_cnt/_043_ ),
    .X(\u_cnt/_014_ ));
 sky130_fd_sc_hd__a32oi_1 \u_cnt/_179_  (.A1(\u_cnt/running ),
    .A2(\u_cnt/_036_ ),
    .A3(\u_cnt/_084_ ),
    .B1(\u_cnt/_095_ ),
    .B2(cnt_o[13]),
    .Y(\u_cnt/_044_ ));
 sky130_fd_sc_hd__nor2_1 \u_cnt/_180_  (.A(\u_cnt/_042_ ),
    .B(\u_cnt/_044_ ),
    .Y(\u_cnt/_015_ ));
 sky130_fd_sc_hd__inv_1 \u_cnt/_181_  (.A(cnt_o[23]),
    .Y(\u_cnt/_045_ ));
 sky130_fd_sc_hd__a21oi_1 \u_cnt/_182_  (.A1(\u_cnt/_045_ ),
    .A2(\u_cnt/_103_ ),
    .B1(\u_cnt/_088_ ),
    .Y(\u_cnt/_016_ ));
 sky130_fd_sc_hd__nand2_1 \u_cnt/_183_  (.A(cnt_o[8]),
    .B(\u_cnt/_075_ ),
    .Y(\u_cnt/_046_ ));
 sky130_fd_sc_hd__inv_1 \u_cnt/_184_  (.A(\u_cnt/_046_ ),
    .Y(\u_cnt/_047_ ));
 sky130_fd_sc_hd__and3_1 \u_cnt/_185_  (.A(cnt_o[9]),
    .B(cnt_o[10]),
    .C(\u_cnt/_047_ ),
    .X(\u_cnt/_048_ ));
 sky130_fd_sc_hd__o211ai_1 \u_cnt/_186_  (.A1(\u_cnt/_088_ ),
    .A2(\u_cnt/_084_ ),
    .B1(\u_cnt/_048_ ),
    .C1(cnt_o[11]),
    .Y(\u_cnt/_049_ ));
 sky130_fd_sc_hd__a221oi_1 \u_cnt/_187_  (.A1(\u_cnt/_036_ ),
    .A2(\u_cnt/_084_ ),
    .B1(\u_cnt/_049_ ),
    .B2(\u_cnt/_070_ ),
    .C1(\u_cnt/_088_ ),
    .Y(\u_cnt/_017_ ));
 sky130_fd_sc_hd__o21ai_0 \u_cnt/_188_  (.A1(\u_cnt/_076_ ),
    .A2(\u_cnt/_096_ ),
    .B1(\u_cnt/_095_ ),
    .Y(\u_cnt/_050_ ));
 sky130_fd_sc_hd__a31oi_1 \u_cnt/_189_  (.A1(\u_cnt/running ),
    .A2(\u_cnt/_048_ ),
    .A3(\u_cnt/_084_ ),
    .B1(cnt_o[11]),
    .Y(\u_cnt/_051_ ));
 sky130_fd_sc_hd__a21oi_1 \u_cnt/_190_  (.A1(cnt_o[11]),
    .A2(\u_cnt/_050_ ),
    .B1(\u_cnt/_051_ ),
    .Y(\u_cnt/_018_ ));
 sky130_fd_sc_hd__inv_1 \u_cnt/_191_  (.A(cnt_o[10]),
    .Y(\u_cnt/_052_ ));
 sky130_fd_sc_hd__o211ai_1 \u_cnt/_192_  (.A1(\u_cnt/_088_ ),
    .A2(\u_cnt/_084_ ),
    .B1(\u_cnt/_047_ ),
    .C1(cnt_o[9]),
    .Y(\u_cnt/_053_ ));
 sky130_fd_sc_hd__a21oi_1 \u_cnt/_193_  (.A1(\u_cnt/_052_ ),
    .A2(\u_cnt/_053_ ),
    .B1(\u_cnt/_050_ ),
    .Y(\u_cnt/_019_ ));
 sky130_fd_sc_hd__o21ai_0 \u_cnt/_194_  (.A1(\u_cnt/_046_ ),
    .A2(\u_cnt/_096_ ),
    .B1(\u_cnt/_095_ ),
    .Y(\u_cnt/_054_ ));
 sky130_fd_sc_hd__nand2b_1 \u_cnt/_195_  (.A_N(cnt_o[9]),
    .B(\u_cnt/running ),
    .Y(\u_cnt/_055_ ));
 sky130_fd_sc_hd__a21oi_1 \u_cnt/_196_  (.A1(\u_cnt/_047_ ),
    .A2(\u_cnt/_084_ ),
    .B1(cnt_o[9]),
    .Y(\u_cnt/_056_ ));
 sky130_fd_sc_hd__a21oi_1 \u_cnt/_197_  (.A1(\u_cnt/_054_ ),
    .A2(\u_cnt/_055_ ),
    .B1(\u_cnt/_056_ ),
    .Y(\u_cnt/_020_ ));
 sky130_fd_sc_hd__inv_1 \u_cnt/_198_  (.A(cnt_o[8]),
    .Y(\u_cnt/_057_ ));
 sky130_fd_sc_hd__o21ai_0 \u_cnt/_199_  (.A1(\u_cnt/_088_ ),
    .A2(\u_cnt/_084_ ),
    .B1(\u_cnt/_075_ ),
    .Y(\u_cnt/_058_ ));
 sky130_fd_sc_hd__a21oi_1 \u_cnt/_200_  (.A1(\u_cnt/_057_ ),
    .A2(\u_cnt/_058_ ),
    .B1(\u_cnt/_054_ ),
    .Y(\u_cnt/_021_ ));
 sky130_fd_sc_hd__nor2_1 \u_cnt/_201_  (.A(\u_cnt/_073_ ),
    .B(\u_cnt/_074_ ),
    .Y(\u_cnt/_059_ ));
 sky130_fd_sc_hd__nand2_1 \u_cnt/_202_  (.A(cnt_o[6]),
    .B(\u_cnt/_059_ ),
    .Y(\u_cnt/_060_ ));
 sky130_fd_sc_hd__o21ai_0 \u_cnt/_203_  (.A1(\u_cnt/_060_ ),
    .A2(\u_cnt/_096_ ),
    .B1(\u_cnt/_095_ ),
    .Y(\u_cnt/_061_ ));
 sky130_fd_sc_hd__nand2_1 \u_cnt/_204_  (.A(\u_cnt/_072_ ),
    .B(\u_cnt/running ),
    .Y(\u_cnt/_062_ ));
 sky130_fd_sc_hd__a31oi_1 \u_cnt/_205_  (.A1(cnt_o[6]),
    .A2(\u_cnt/_059_ ),
    .A3(\u_cnt/_084_ ),
    .B1(cnt_o[7]),
    .Y(\u_cnt/_063_ ));
 sky130_fd_sc_hd__a21oi_1 \u_cnt/_206_  (.A1(\u_cnt/_061_ ),
    .A2(\u_cnt/_062_ ),
    .B1(\u_cnt/_063_ ),
    .Y(\u_cnt/_022_ ));
 sky130_fd_sc_hd__o21ai_0 \u_cnt/_207_  (.A1(\u_cnt/_088_ ),
    .A2(\u_cnt/_084_ ),
    .B1(\u_cnt/_059_ ),
    .Y(\u_cnt/_064_ ));
 sky130_fd_sc_hd__a21oi_1 \u_cnt/_208_  (.A1(\u_cnt/_071_ ),
    .A2(\u_cnt/_064_ ),
    .B1(\u_cnt/_061_ ),
    .Y(\u_cnt/_023_ ));
 sky130_fd_sc_hd__nor2b_1 \u_cnt/_209_  (.A(cnt_o[5]),
    .B_N(\u_cnt/running ),
    .Y(\u_cnt/_065_ ));
 sky130_fd_sc_hd__a41o_1 \u_cnt/_210_  (.A1(cnt_o[3]),
    .A2(cnt_o[4]),
    .A3(\u_cnt/_068_ ),
    .A4(\u_cnt/_084_ ),
    .B1(cnt_o[5]),
    .X(\u_cnt/_066_ ));
 sky130_fd_sc_hd__o21a_1 \u_cnt/_211_  (.A1(\u_cnt/_090_ ),
    .A2(\u_cnt/_065_ ),
    .B1(\u_cnt/_066_ ),
    .X(\u_cnt/_024_ ));
 sky130_fd_sc_hd__a41oi_1 \u_cnt/_212_  (.A1(cnt_o[23]),
    .A2(\u_cnt/gate_s2 ),
    .A3(\u_cnt/_101_ ),
    .A4(\u_cnt/_082_ ),
    .B1(ovf_o),
    .Y(\u_cnt/_067_ ));
 sky130_fd_sc_hd__nor2_1 \u_cnt/_213_  (.A(\u_cnt/_088_ ),
    .B(\u_cnt/_067_ ),
    .Y(\u_cnt/_025_ ));
 sky130_fd_sc_hd__dfrtp_1 \u_cnt/_214_  (.CLK(osc_sel_clk),
    .D(\u_cnt/_004_ ),
    .RESET_B(rst_n),
    .Q(cnt_o[0]));
 sky130_fd_sc_hd__dfrtp_1 \u_cnt/_215_  (.CLK(osc_sel_clk),
    .D(\u_cnt/_003_ ),
    .RESET_B(rst_n),
    .Q(cnt_o[1]));
 sky130_fd_sc_hd__dfrtp_1 \u_cnt/_216_  (.CLK(osc_sel_clk),
    .D(\u_cnt/_002_ ),
    .RESET_B(rst_n),
    .Q(cnt_o[2]));
 sky130_fd_sc_hd__dfrtp_1 \u_cnt/_217_  (.CLK(osc_sel_clk),
    .D(\u_cnt/_001_ ),
    .RESET_B(rst_n),
    .Q(cnt_o[3]));
 sky130_fd_sc_hd__dfrtp_1 \u_cnt/_218_  (.CLK(osc_sel_clk),
    .D(\u_cnt/_000_ ),
    .RESET_B(rst_n),
    .Q(cnt_o[4]));
 sky130_fd_sc_hd__dfrtp_1 \u_cnt/_219_  (.CLK(osc_sel_clk),
    .D(\u_cnt/_024_ ),
    .RESET_B(rst_n),
    .Q(cnt_o[5]));
 sky130_fd_sc_hd__dfrtp_1 \u_cnt/_220_  (.CLK(osc_sel_clk),
    .D(\u_cnt/_023_ ),
    .RESET_B(rst_n),
    .Q(cnt_o[6]));
 sky130_fd_sc_hd__dfrtp_1 \u_cnt/_221_  (.CLK(osc_sel_clk),
    .D(\u_cnt/_022_ ),
    .RESET_B(rst_n),
    .Q(cnt_o[7]));
 sky130_fd_sc_hd__dfrtp_1 \u_cnt/_222_  (.CLK(osc_sel_clk),
    .D(\u_cnt/_021_ ),
    .RESET_B(rst_n),
    .Q(cnt_o[8]));
 sky130_fd_sc_hd__dfrtp_1 \u_cnt/_223_  (.CLK(osc_sel_clk),
    .D(\u_cnt/_020_ ),
    .RESET_B(rst_n),
    .Q(cnt_o[9]));
 sky130_fd_sc_hd__dfrtp_1 \u_cnt/_224_  (.CLK(osc_sel_clk),
    .D(\u_cnt/_019_ ),
    .RESET_B(rst_n),
    .Q(cnt_o[10]));
 sky130_fd_sc_hd__dfrtp_1 \u_cnt/_225_  (.CLK(osc_sel_clk),
    .D(\u_cnt/_018_ ),
    .RESET_B(rst_n),
    .Q(cnt_o[11]));
 sky130_fd_sc_hd__dfrtp_1 \u_cnt/_226_  (.CLK(osc_sel_clk),
    .D(\u_cnt/_017_ ),
    .RESET_B(rst_n),
    .Q(cnt_o[12]));
 sky130_fd_sc_hd__dfrtp_1 \u_cnt/_227_  (.CLK(osc_sel_clk),
    .D(\u_cnt/_015_ ),
    .RESET_B(rst_n),
    .Q(cnt_o[13]));
 sky130_fd_sc_hd__dfrtp_1 \u_cnt/_228_  (.CLK(osc_sel_clk),
    .D(\u_cnt/_014_ ),
    .RESET_B(rst_n),
    .Q(cnt_o[14]));
 sky130_fd_sc_hd__dfrtp_1 \u_cnt/_229_  (.CLK(osc_sel_clk),
    .D(\u_cnt/_012_ ),
    .RESET_B(rst_n),
    .Q(cnt_o[15]));
 sky130_fd_sc_hd__dfrtp_1 \u_cnt/_230_  (.CLK(osc_sel_clk),
    .D(\u_cnt/_011_ ),
    .RESET_B(rst_n),
    .Q(cnt_o[16]));
 sky130_fd_sc_hd__dfrtp_1 \u_cnt/_231_  (.CLK(osc_sel_clk),
    .D(\u_cnt/_010_ ),
    .RESET_B(rst_n),
    .Q(cnt_o[17]));
 sky130_fd_sc_hd__dfrtp_1 \u_cnt/_232_  (.CLK(osc_sel_clk),
    .D(\u_cnt/_009_ ),
    .RESET_B(rst_n),
    .Q(cnt_o[18]));
 sky130_fd_sc_hd__dfrtp_1 \u_cnt/_233_  (.CLK(osc_sel_clk),
    .D(\u_cnt/_008_ ),
    .RESET_B(rst_n),
    .Q(cnt_o[19]));
 sky130_fd_sc_hd__dfrtp_1 \u_cnt/_234_  (.CLK(osc_sel_clk),
    .D(\u_cnt/_007_ ),
    .RESET_B(rst_n),
    .Q(cnt_o[20]));
 sky130_fd_sc_hd__dfrtp_1 \u_cnt/_235_  (.CLK(osc_sel_clk),
    .D(\u_cnt/_006_ ),
    .RESET_B(rst_n),
    .Q(cnt_o[21]));
 sky130_fd_sc_hd__dfrtp_1 \u_cnt/_236_  (.CLK(osc_sel_clk),
    .D(\u_cnt/_005_ ),
    .RESET_B(rst_n),
    .Q(cnt_o[22]));
 sky130_fd_sc_hd__dfrtp_1 \u_cnt/_237_  (.CLK(osc_sel_clk),
    .D(\u_cnt/_016_ ),
    .RESET_B(rst_n),
    .Q(cnt_o[23]));
 sky130_fd_sc_hd__dfrtp_1 \u_cnt/_238_  (.CLK(osc_sel_clk),
    .D(\u_cnt/_013_ ),
    .RESET_B(rst_n),
    .Q(tog_o));
 sky130_fd_sc_hd__dfrtp_1 \u_cnt/_239_  (.CLK(osc_sel_clk),
    .D(\u_cnt/_025_ ),
    .RESET_B(rst_n),
    .Q(ovf_o));
 sky130_fd_sc_hd__dfrtp_1 \u_cnt/_240_  (.CLK(osc_sel_clk),
    .D(gate_en),
    .RESET_B(rst_n),
    .Q(\u_cnt/gate_s1 ));
 sky130_fd_sc_hd__dfrtp_1 \u_cnt/_241_  (.CLK(osc_sel_clk),
    .D(\u_cnt/gate_s1 ),
    .RESET_B(rst_n),
    .Q(\u_cnt/gate_s2 ));
 sky130_fd_sc_hd__dfrtp_1 \u_cnt/_242_  (.CLK(osc_sel_clk),
    .D(\u_cnt/gate_s2 ),
    .RESET_B(rst_n),
    .Q(\u_cnt/running ));
 assign busy = busy_r;
 assign done = done_r;
 assign overflow = ovf_r;
endmodule
