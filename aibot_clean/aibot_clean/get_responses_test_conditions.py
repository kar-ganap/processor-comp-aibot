import openai
import re
import time
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

def video_description_summary(video_description):
    time.sleep(20)
    openai.api_key = os.getenv('OPENAI_API_KEY')
    if not openai.api_key:
        raise ValueError("OPENAI_API_KEY environment variable is not set")
    prompt_preamble = 'Please tell if the following ' \
                      'YouTube video description mentions ' \
                      'about any comparison between Intel and AMD products.' \
                      'If it does, please respond saying Intel and AMD are being' \
                      'compared. If it does not,please respond with a simple "No".' \
                      'Note that in the latter case, please do not include the keywords ' \
                      'Intel or AMD in your response. In the former, please include the names of' \
                      'both Intel and AMD in your response.'
    gpt_model = 'gpt-3.5-turbo-0125'
    prompt = prompt_preamble + '\n' + video_description
    response = openai.ChatCompletion.create(messages=[{"role": "user", "content": prompt}], model=gpt_model)
    print(f"GPT response is:{response['choices'][0]['message']['content']}")
    return response['choices'][0]['message']['content']


def get_test_conditions_chatgpt(url_text):
    openai.api_key = os.getenv('OPENAI_API_KEY')
    if not openai.api_key:
        raise ValueError("OPENAI_API_KEY environment variable is not set")
    test_condition_keys = ['Data collected by',
                           'Processor Base Power (PL1)',
                           'Maximum Turbo Power (PL2)',
                           'Tau',
                           'IccMAX',
                           'Memory Make',
                           'Memory Model',
                           'Number of DIMMs',
                           'Memory speed (MT/s)',
                           'Memory Timings',
                           'Motherboard Make',
                           'Motherboard Model',
                           'Power supply make',
                           'Power supply model',
                           'Power rating',
                           'BIOS version',
                           'MCU version',
                           'Graphics Card Make',
                           'Graphics Card Model',
                           'TGP',
                           'Cooler',
                           'SSD Make',
                           'SSD Model']
    test_conditions_prompt_preamble = 'Please go through the text below to answer the following questions. ' \
                                      'Since I’m using the answer for downstream processing, ' \
                                      'I’d like it to be succinct in the format described below. ' \
                                      'If the answer is unavailable for a particular question or if it consists of conflicting' \
                                      ' or unclear pieces of information, simply respond with “NA”.' \
                                      ' Please do not use ***any*** other format for your response as it will break my parsing.'\
                                      ' The acceptable format for every question is the exact question ending a question mark ' \
                                      'followed by answer adhering to the respective instruction. There is no need to respond with' \
                                      ',for example, the processor base power is x to the first question below;' \
                                      'simply respond with x following the question mark. Also, to repeat, do not skip any question; ' \
                                      'respond with an "NA" if it cannot be answered reasonably' \
                                      'Following are the questions: ' \
                                      '1) Who collected the testing data? ' \
                                      'Answer is a name of an individual ' \
                                      '2) What is the processor base power? ' \
                                      'Answer is one of watts, auto or unlimited ' \
                                      '3) What is the maximum turbo power? ' \
                                      'Answer is one of watts, auto or unlimited ' \
                                      '4) What is the tau? ' \
                                      'Answer is a numerical value ' \
                                      '5) What is the IccMAX? ' \
                                      'Answer is one of amps, auto or unlimited ' \
                                      '6) What is the make of the memory? ' \
                                      'Answer is a company name ' \
                                      '7) What is the model of the memory? ' \
                                      'Answer is an SKU alphanumeric possibly including a hyphen ' \
                                      '8) How many DIMMs are there? ' \
                                      'Answer is a numerical value ' \
                                      '9) What is the memory speed? ' \
                                      'Answer is in MT/s ' \
                                      '10) What are the memory timings? ' \
                                      'Answers are numerical values in microseconds ' \
                                      '11) What is the make of the motherboard? ' \
                                      'Answer is a company name ' \
                                      '12) What is the model of the motherboard? ' \
                                      'Answer is an SKU alphanumeric possibly including a hyphen ' \
                                      '13) What is the make of the power supply? ' \
                                      'Answer is a company name ' \
                                      '14) What is the model of the power supply? ' \
                                      'Answer is an SKU alphanumeric possibly including a hyphen ' \
                                      '15) What is the power rating? ' \
                                      'Answer is a numerical value in watts ' \
                                      '16) What is the BIOS version? ' \
                                      'Answer is possibly an alphanumeric ' \
                                      '17) What is the MCU version? ' \
                                      'Answer is possibly an alphanumeric ' \
                                      '18) What is the make of the graphics card? ' \
                                      'Answer is a company name ' \
                                      '19) What is the model of the graphics card? ' \
                                      'Answer is an SKU alphanumeric possibly including a hyphen ' \
                                      '20) What is the total graphics power (TGP)? ' \
                                      'Answer is a numerical value ' \
                                      '21) What type of cooler is being used? ' \
                                      'Answer is a free-form text but please do not exceed 10 words in describing it, summarize if needed ' \
                                      '22) What is the make of the SSD? ' \
                                      'Answer is a company name ' \
                                      '23) What is the model of the SSD? ' \
                                      'Answer is an SKU alphanumeric possibly including a hyphen'


    prompt = test_conditions_prompt_preamble + '\n' + url_text

    response = openai.ChatCompletion.create(messages=[{"role": "user", "content": prompt}], model = "gpt-4")

    parsed_response_cleaned = response['choices'][0]['message']['content']

    #parsed_response_cleaned += '\n'

    #print(response)

    pattern = r'\?(.*?)\n'

    matches = re.findall(pattern, parsed_response_cleaned + '\n')
    matches = [match.strip() for match in matches]

    test_conditions = {}
    for i, match in enumerate(matches):
        test_conditions[test_condition_keys[i]] = match

    return test_conditions

if __name__=="__main__":
    url_text = "Intel’s next-generation “Meteor Lake” processors have arrived in laptops, bringing local artificial intelligence (AI) " \
               "crunching silicon to mainstream mobile Windows 11 PCs through the chip giant's new neural processing unit (NPU). " \
               "Thanks to a brand-new Swift Go 14 laptop provided to us by Acer, we've conducted a host of benchmarks on one of the " \
               "first production models featuring an Intel Core Ultra 7 chip. The new Intel Core Ultra line is much more than a major rebrand," \
               " introducing Intel’s new microarchitecture, hugely improved integrated graphics, and the firm's new 7-nanometer (7nm) " \
               "manufacturing process, in addition to its first generation of AI processing hardware. Here's what we found to shout about " \
               "in the first set of Intel Core Ultra 7 numbers. (We also have speeds and feeds on all the new chips announced today.)" \
               "What’s New With Meteor Lake? We already have a Meteor Lake deep-dive linked above that covers the ins and outs of this " \
               "new microarchitecture, but let’s do a quick recap. Meteor Lake is Intel’s biggest architectural shift in more than 40 years. " \
               "The chip maker had produced 'monolithic' silicon chips (where all parts of the CPU exist on the same chip) up to this point, " \
               "with all components manufactured at the same time. Meteor Lake upends that with Intel’s Foveros packing technology that uses 3D" \
               " “stacking” to combine separate components into the same chip. This is such a fundamental change because the pieces, called " \
               "chiplets or tiles,can be manufactured and designed separately. The advantages from this are profound and many: " \
               "For instance, newer CPU cores could be dropped into an existing chip while keeping the rest of it the same, " \
               "minimizing time to market. Foveros also improves the “binning” process. With monolithic design, even one key defective " \
               "part of a CPU could render the entire chip defective and therefore useless. With Foveros, however, the defective components " \
               "can be QA'd separately and, as a result, keep the rest of the chip from the reject pile. Think of Foveros as interchangeable " \
               "parts on the smallest and most complicated scale imaginable. Meteor Lake is also the first time we’re seeing the Intel 4 " \
               "process node, which uses 7nm parts, a significant advancement from Intel 7, which is 10nm at the smallest. It also introduces " \
               "special high-speed interconnects that allow all parts of the CPU to talk to each other. You'll find four tiles that make up a " \
               "Meteor Lake CPU: Compute: The most advanced tile; featuring the Performance and Efficient cores Graphics: Contains the Intel Arc or Intel " \
               "Graphics integrated graphics processor SoC: Contains the new Low Power Island E-cores, the NPU AI engine, wireless and display " \
               "technologies (including Wi-Fi 6E and Wi-Fi 7), and the integrated memory controller I/O: Handles external connections from " \
               "technologies such as PCI Express Gen 5 and Thunderbolt 4. That’s just a quick recap—remember to hit our Meteor Lake deep-dive " \
               "for more. Intel Core Ultra 7: Detailing Intel's Latest H-Class Processor We’ve performed our first Meteor Lake tests on an Acer " \
               "Swift Go 14 ultraportable laptop with an Intel Core Ultra 7 155H processor with a 28-watt (28W) processor base power (PBP) rating. " \
               "That last bit about the wattage seems odd: H-class chips have traditionally been rated for 45W, so why is this chip running at just 28W? " \
               "In short, Intel has replaced its P-class processors (which existed in the 12th and 13th Gen Core chips) with a power-consumption-adjustable H-class. " \
               "In essence, the 28W H-class is the new P-class. That could be confusing for consumers, though. Unless you know the wattage of the H-class chip, " \
               "you might not get all the performance you think you’re getting, as a 28W chip will have much less performance than a 45W chip, all else being equal. " \
               "(Regardless, Meteor Lake will continue to provide a 15W U-class.) As for the Core Ultra 7 155H, this chip has six Performance cores and 10 Efficient cores, " \
               " giving it the ability to process 22 threads at once. (The P-cores support simultaneous multithreading.) The P-cores have a 3.8GHz base clock and a maximum turbo " \
               "clock of 4.8GHz. The Swift Go 14 laptop pairs this CPU with 16GB of LPDDR5 memory running at 6,400MHz and Intel's own new-and-improved Arc integrated graphics." \
               "Acer Swift Go 14: The Dime Tour Our full review of this Swift Go 14 is forthcoming—it’s been redesigned since we last reviewed it—but here’s a quick tour. " \
               "This laptop starts with a 14-inch, 1,920-by-1,200-pixel touch screen and an all-metal case design that measures 0.55 by 12.3 by 8.6 inches (HWD). It weighs about 3 pounds." \
               "Opening the lid raises the chassis, allowing better airflow to the fans and creating a slight angle for typing. The large fan exhaust aims at the display hinge. " \
               "I noticed the fans were on more often than not. Connectivity includes two Thunderbolt 4 ports, an HDMI 2.1 video output, two USB 3.2 Type-A ports, and a MicroSD slot. " \
               "The Swift has a fingerprint reader built into its power button and a high-resolution 1440p camera over the screen. The AI features in the " \
               "Core Ultra 7 CPU allow the webcam to support Windows Studio Effects, such as automated background blur. Testing the Intel Core Ultra 7 155H: CPU Performance " \
               "We've compared the new Intel chip within the Swift Go 14 with a cornucopia of laptops featuring different processors, including two differently configured Qualcomm Snapdragon Elite X Oryon ' \
               'reference laptops that show the potential of Qualcomm Oryon-based systems slated to debut in mid-2024. (Qualcomm's Configuration A below was set up in a much higher total device power-consumption " \
               "regimen than Configuration B; hit the link for much more detail on that.) We also included the Framework Laptop 13 and the Lenovo Yoga 9i Gen 8 with the Intel Core i7-1360P " \
               "(the closest 13th Gen analogue to the Core Ultra 7 as configured here), the Intel Core i7-1255U-equipped Microsoft Surface Laptop 5 15-inch, the AMD Ryzen 7 " \
               "7736U-equipped HP Dragonfly Pro, and the Apple M2 MacBook Air 15-inch. This isn’t a perfect comparison by any means, especially" \
               " since some of these machines use ARM-based processors (and the Qualcomm Oryon PCs were bulked out with 64GB of RAM), but we also want to see " \
               " exactly how the latest available chips from all three providers perform. This array of machines should give you a ballpark idea of what " \
               "to expect in 2024 (save for AMD's just-announced Ryzen 8000 series, which we haven't had the opportunity to test yet). Our CPU tests include Cinebench 2024, " \
               "which uses all cores and threads to render a complex image, and the cross-platform Geekbench 6.2, which has single- and- multi-threaded CPU stress tests. " \
               "Acer's Cinebench 2024 multi-threaded test doesn’t appear in these results because it either reported strange scores (see the screen below, 1.29 million " \
               "Cinebench units is highly unlikely!) or crashed on our sample, something that’s likely software-related, tied to the very early nature of the platform. " \
               "We were unable to get to the bottom of this at launch time, but will update this piece if and when we do. The single-core test appeared to run fine, " \
               "though the Acer stood near the rear of the pack. Meanwhile, the Acer showed its teeth in Cinebench 23 and Geekbench 6: " \
               "It dominated the last-generation Cinebench test and posted hefty single-core and especially substantial multi-core Geekbench scores. " \
               "Only the Snapdragon Elite X Oryon laptops outdid the Acer in the latter test. Testing the Intel Core Ultra 7 155H: AI Performance " \
               "Now, we move on to UL’s Procyon AI inferencing test, a trial that illustrates relative AI operations on several local AI engines. On Windows PCs, " \
               "UL's Procyon AI Inference benchmark meausures the performance of dedicated AI processing hardware using common machine-vision tasks across several " \
               "different neural networks. Subtests within the benchmark include a mobile-based image recognition test (MobileNet V3), " \
               "comprehensive image classification (Inception V4), object detection in images (YOLO V3), image segmentation (DeepLab V3), " \
               "AI image upscaling (Real-ESRGAN), and image subject recognition (ResNet 50). Lower times are better in all tests. We used the Qualcomm " \
               "SNPE engine for the ARM-based systems, while the Intel chips used Intel OpenVINO’s back end with integer calculations. We have numbers " \
               "for only a few of these units. The real comparison is between the Acer and the Framework 13, the only other Intel-powered laptop in this " \
               "group that we had on hand to generate test results for, and lacking an NPU. The Acer dominated, with 215 points to 75, suggesting its " \
               "built-in AI processing potential is much better than in previous-generation Intel chips relying on CPU and GPU alone. While it may seem " \
               "that the Qualcomm reference designs blew the Intel Core Ultra away, they're working on a different test engine and therefore aren't " \
               "necessarily all that comparable. More AI-focused tests will be necessary down the road to see how to weigh the different models at play. Testing the Intel Core Ultra 7 " \
               "155H: Graphics Performance Our graphics performance tests include UL’s 3DMark Wild Life Extreme and the 1080p Aztec Ruins subtest from " \
               "GFXBench for cross-platform comparisons and relative ease to run. The Acer’s Intel Arc graphics proved faster than the previous" \
               "-generation Intel Iris Xe graphics in the Framework, Lenovo, and Microsoft Surface laptops, with clear generational gains. " \
               "However, it was still behind the Apple’s M2 chip and (in a surprise showing) couldn’t catch the Qualcomm laptops. " \
               "Still, these numbers suggest that laptops using Intel Arc integrated graphics may be able to power some light, low-res 3D gaming without " \
               "a dedicated graphics processor. We'll investigate integrated Arc's graphics potential more in coming reviews. Testing the Intel Core Ultra 7 155H: " \
               "Applications Performance Our last test is the everyday-productivity benchmark PCMark 10, specifically the PCMark 10 Applications " \
               "subtest that measures performance in an installed and licensed Microsoft Office suite, including Word, Excel, PowerPoint, and the like. " \
               "We have results for just the Acer and the two Qualcomm units here. The Acer didn’t beat them, but it came close, which is impressive " \
               "since those Qualcomm units have demonstrated exceptionally speedy performance so far. It should suffice to say that the Intel Core Ultra 7 " \
               "will be more than ready for the productivity apps you use the most. Intel Core Ultra Teases Meteoric Gains in AI and Graphics Our very first Intel Meteor Lake " \
               "test results are promising, though plenty remains unanswered. The Core Ultra 7 in Acer’s Swift Go 14 demonstrated notable generational " \
               "performance gains versus laptops featuring 12th and 13th Gen Intel Core chips, as well as an AMD Ryzen 7 7000 U-series laptop. It wasn’t quite a match for " \
               "Qualcomm’s Snapdragon X Elite, but those were reference designs and not final products. The Snapdragon systems aren't expected until midyear 2024. " \
               "Core Ultra systems, on the other hand, are here today. (See our hands-ons with Meteor Lake-based Lenovo ThinkPad X1 and MSI Prestige machines that are " \
               "hitting the streets now.) The biggest performance gains we saw from Meteor Lake were in AI performance, shocking no one, " \
               "thanks to its onboard NPU. AI benchmarking needs to mature, though, to be able to make meaningful comparisons between platforms. " \
               "We also noted significant bumps in integrated graphics performance from its onboard Intel Arc graphics, enough to suggest that light gaming" \
               "might be possible without a dedicated GPU. We'll have to dig in with some games and the integrated Arc GPU after the launch and the initial" \
               "driver updates. Also: Overall, we feel like we just scratched the surface of what this platform is capable of, " \
               "since the Core Ultra 7 155H we tested was limited to 28W of power. We can’t wait to see how it performs with the full 45W " \
               "and in other variants. (Intel has unveiled eight Core Ultra chip SKUs so far, detailed in this article.) " \
               "Stay tuned: More Meteor Lake laptops are streaking into PC Labs as you read this."
    #url = 'https://pcmag.com/news/meteor-lake-first-tests-intel-core-ultra-7-benched-for-cpu-graphics-and'
    url_text2 = "Intel is launching new desktop CPUs today so here's my review of the flagship core I9 14 900k " \
                "there are two ways to view this lunch I think the way in hell would prefer you to think about it is to consider " \
                "that these are 14th gen CPUs and that means they are newer and better than the previous generation because 14 is " \
                "obviously a higher number than 13 so take my money and tell him lets all get ready to upgrade the other much more " \
                "accurate way would be to consider the code name for this lab Raptor Lake refresh and just remind yourself that the two " \
                "most significant things that typically make for faster CPUs which are a manufacturing process node shrink and or newly " \
                "designed microarchitecture are notably absent from this launch and what we're really looking at or 13th Genesee fuse with " \
                "some small increases the clock speed apartment 214 704 Marty courson 13th 7 okay to have an aversion to sampling the $700 " \
                "chips so I have nothing to report on that one at this time but what Intel would really like to be able" \
                "say is it they once again have the fastest CPU for PC gaming and so I'll be comparing the 4900 K to their previous Contender " \
                "for that Crown 'the 3900k as well as AMD ryzen 97950 X 3D this is one of my favorite places to buy PC parts so if you're " \
                "building your credit your PC I highly recommend making your way down to one of their 25 retail stores in the US they have " \
                "consistently competitive prices and an excellent selection of PC hardware and other Tech goodies and they have a custom PC " \
                "Builder on the Microcenter website using suspect that your ring it will show you Parts in store at your nearest location " \
                "while ensuring compatibility then you can pick up in store or have their Pros assemble it for you so quickly sponsor week " \
                "in the description to find a Micro Center near you okay I'll be honest to the only thing I find refreshing about this launch " \
                "is a fact that since we're not dealing with new architecture anything I can dispense with the explainer part of the video " \
                "and get right into the testing open benchmarks to compute tests as well as gaming test run at 1080P and 4K 1080 because Laura" \
                " resolutions are typically more CPU bound and will demonstrate performance differences between the seat fuse more clearly " \
                "and because High refresh rate 1080p gaming is definitely a thing as well and for Kate because it's much more likely that " \
                "someone with this setup which includes an RTX 4090 would be running a higher resolution Monitor and even the 4K tests are " \
                "more Chief you bound I wanted to provide any one who is already running some of these high-end Hardware configurations an " \
                "idea of what the performance uplift would actually be if they upgraded it so here are the stats and specs for the three " \
                "seat fuse and testing today you are probably familiar with much of this information but do know that apart from the max " \
                "boost clock the specs between the 3900 K in 14 900k are pretty much identical 14th gen CPU RSM to support higher ddr5 " \
                "speeds up to 8,000 transfers per second and they now have per quarter throttling which is nice I suppose but personally " \
                "I'd prefer a c do they can just maintain reasonable temperatures especially with a $200 plus 360 ml in one liquid cooler " \
                "instead of hitting 92 100 see as the 14 900k does regularly causing it to require throttling as it seeks to Output maximum " \
                "performance but the same could be said for amd's 7950 X to be fair the price listing here is also an estimate as Intel still " \
                "only provides pricing that's cost for 1,000 units in their press briefings rather than MSRP the tray price is $590 " \
                "for the 49ers okay so I'm going with a conservative 600 bucks here although we'll probably see retailers putting them up " \
                "for a 600 to $650 for 550 bucks as of this week and the 7950 x3d is going for about six hundred and fifty to $670 here's " \
                "a look at my test bed setups for memory I'm using to 32 GB G skill ddr5 kids I tried nz5 Neil kit with Expo settings for " \
                "an 5 and they're closest equivalent XMP settings kit for it which is a trident Z RGB kit both are rated four or five six " \
                "thousand speed and seal 30 timing you were going with the fastest one currently available which is the RTX 1490 represented " \
                "by the founders Edition from India and for the CPU Cooler we have a 360 mm the Corsair h150i Elite LCD set up in open test " \
                "beds with radiator fans pushing air across the motherboard CPU socket and vrms for consistency I'm running clean installations" \
                " of Windows 1122 H2 which does include some security updates which reduced performance slightly verses 22 H1 and my Asus " \
                "motherboards have their XMP or Expo profile enabled and aggressive fan profile setup so running at 95 to 100% fan speed " \
                "underload and I also disabled Jesus in the CER multi-core enhancement because it can result in an inconsistent test results " \
                "until has power delivery profiles for 14th gen the ICC Max limits to 307 amps or four hundred amps but they seem z790 hero " \
                "just goes with an unlimited icees Max setting which pumps at the 511.75 amps but none of that really matters because you'll " \
                "hit a temperature limit well before a power limit as we're about to see here's a quick look at CPU temps for the 14k during " \
                "my handbrake testing as you can see five of the peak or has got into the red during this 2-minute test with three of them " \
                "hitting 100 see the quarters that are most likely to hit High temps are the quarters that are boosting to 5.6 gigahertz which " \
                "is understandable but it should be noted that those six gigahertz advertise frequencies are only a chewable temporarily and " \
                "I had wanted to see in both computer and gaming test so like hey at least allow me to confirm that pork or thermal throttling " \
                "works for the 4900 K is at least slightly more graceful it dealing with these situations than the 3900 Kay here's some power " \
                "draw numbers including the see if you pack his power draw cross all tests and the system power draw for blender and in a " \
                "couple games which for those results also includes the power draw for the RTX 4090 all else aside the 7950 x 3 is still way more efficient than the 3900 K or 14 900k which is largely attributable to it being a 5 nanometers CPU vs Intel's chips are '" \
                "still based on Intel 7 manufacturing which you can classify as a 10nm node-based on transistor density and now it's time for the " \
                "benchmarks starting with cinebench R20 3 using all cores and threads 14900 K1 this test coming in about 2.5% faster than the 3900 " \
                "k950 X3 he was about 5% slower here are they single thread scores or Intel already had a healthy lead and to the six gigahertz Peaks " \
                "clock speed gave the 4900 cave just a bit of a bump for 2.7% win over the 3900 K CPU Mark is part of the past month performance test " \
                "now updated to version 11 and in the multi-threaded test 14th 100K was able to Edge out the 3900k by less than 1% but both lost to the " \
                "rising Flag ship which beat the new Intel CPU by 4.4% in CPU mark single-threaded the 14 900k again scored a win it was 3.4% " \
                "faster than lasts Jen it's also more than 10% in front of the 7950 x3d here blender 3.6 is next which is a free and open " \
                "source 3D Creations sweet the open data 3.1 test provides a sample permanent scar across three tests scenes monster junk s" \
                "hop and classroom the 7950 x3d took the win here just shy of 10% faster than either Intel CPU both of which performed in an " \
                "eerily similar way almost like they're practically the same CP or something next we have video transcoding via handbrake " \
                "processing a 150 MB h.264 4K video down to 1080p with the fast preset the encoding speed is shown as a frame rate and once " \
                "again the 14 900k was about 0.9% faster than the 3900 K outputting 77.7 frames per second at the 9.3% win over the 7950 X 3D " \
                "movie by Cass group it makes photo-real imagery and animations the 7950 x3d score of 28001 57 allowed it to stay on top of " \
                "the 4900 K by a healthy 11.2% the corona renderer is available stand alone or as a plug-in for 3 Studio Max or Cinema 4D " \
                "and we're looking at that time to render so lower is better not too much to explain to S difference in times and identical " \
                "performance from the Intel CPUs yet again rounding at our computer tests we have 7-Zip testing basics of compression in " \
                "decompression in the compression test all products were around 170,000 mixed with the 14 900k coming in 5.7% faster than a " \
                "7950 XR80 and 0.4% faster than the 3900 K in decompression ryzen chips have done well historically and the 7950 X3 he " \
                "continued that Trend hitting 250367 MEPS for a 22% win versus T14 900k who got the gaming benchmarks where I tested all " \
                "the games at 1080P and 4K except 3 and 6 is in addition this is 3 mark x extreme a synthetic DirectX 12 Benchmark from " \
                "3 x 40 90s Graphics core did not fluctuate much at all between the three CPUs they're all within about 1% with a slight " \
                "Edge for Intel CPU test is a better comparison and hear the 4900 Kate took a 4.4% win over the 13 900k and a 2.8% lead on " \
                "the 7950 X3 please note that they are not included in my cumulative performance numbers the rest of the games are " \
                "those starting with Far Cry 6 and at 4K the 4900 can manage to lose to at the last gem counterpart although it was only by " \
                "one to 2% and we are very GPU bound here so let's look at 1080p where the 14 900k still lost two frames I reread these " \
                "tests to confirm and while the 7950 x3d ultimately took the win here it's another symptom of how similar the Intel CPUs " \
                "are the results can look like this next we have Shadow of the Tomb Raider let's see if the 4900 cake and it was still " \
                "ever so slightly slower than the 3900 K this is unfair though 4K results their GP limited so here is 1080p goodness the new " \
                "CPU has earned its 14th ten title with a 0.8% win over last-gen of course it's almost 300 FPS here leaving the 4900 K 11% " \
                "behind so there's that too in cyberpunk 2077 at 4K we once again had very similar average frame rates with the 4900 K about " \
                "a 1% when when we switched it to 1080 this time though the 4900 Kay at last took the lead in a substantive sort of way if " \
                "you consider to percents to be substantive it was at least almost 6% ahead of these 7950 x3d Horizon zero Dawn is next using" \
                " the favorite poly preset and the 7950 X3 was slightly ahead at 4K at about three and a half percent in the 1080 results " \
                "Intel's 14900 can gain some ground on the 7950 x 20 ft in the 3900k by 2.2% but still wasn't able to pass up the competition" \
                "continuing on the starfields a new title in my mix which was running with the high graphics reset at 4K that meant about 83 " \
                "to 85 FPS out of the RTX 4090 with the 3900k once again saying I'm not dead yet in scoring at 1080 the 4900 K managed to " \
                "jump into the lead 131.3 FPS which was 1.2% faster than the 3900 K and 10% faster than the 7950 x3d title is civilization " \
                "6 Gathering storm and here I used the Gathering storm AI Benchmark this test isn't included in my final Roundup but I wanted " \
                "to show a situation where see if you capabilities are determined to buy a I turn time rather than how many frames it can " \
                "squeeze out of a GPU it didn't turn out very exciting though with all three see if you was getting a turn time of just over " \
                "25 seconds and now for the best part of my Benchmark Review videos where I reduce much data it down to a few summary " \
                "comparisons I wish this slide was less boring but here are my computer and gaming results across all multi-threaded test " \
                "for compute and including the five games extreme urgency of 64 gaming 3900k is the zero point somehow the 4900 K was slightly " \
                "slower than the 3900 ka4ka little those are very GPU bounds test at 1080p it was faster as Intel intended but only by 1% and " \
                "four computes about a 1.2% boost with a 7950 XR80 taking the win thanks to strong performance in blender the rate and 7-Zip " \
                "prices because it's nice to see everything on one page I am using the current retail price for existing see if you's not " \
                "MSRP and I couldn't help but note The Insider quite muster the courage to charge 650 bucks at lunch for the 4900 K as " \
                "they did with the 12 900k a couple years back that at least two places it in a competitive position given that it couldn't " \
                "quite take a commanding lead with raw performance but what can I say to wrap up well I'm very glad that AMD and Intel " \
                "are so close to each other in terms of gaming and compute performance it does not make for a very dramatic or exciting " \
                "Benchmark Review the 14 900k exists it's priced somewhat competitively it's slightly better than last Jen and otherwise it was quite " \
                "underwhelming I didn't tell could only do so much with the mid-tier refresh practically speaking though the 4900 Cade doesn't have a " \
                "lot to offer anyone with a 12th to 13th Genesee if you already in their system as an upgrade likewise Gamers were building a new " \
                "rig can save a lot by going with something like a 5800 X 3D or 7800x 3D which offer comfortable gaming performance for way less money " \
                "if you need a lot of compute power you probably do better with the 7950 X stand for mixed-use to 7950 x3d would be my recommendation " \
                "for now with the added bonus that amd's socket and five platform is a new platform with future generations of see if he's promised " \
                "where is Intel's current LJ 1700 platform is effectively end of life after the 14th of June launch completed in early 2024 it will " \
                "be your place to buy Arrow Lake and ogier 1051 motherboards which should feature both new CPU architecture and addae " \
                "shrink in mid-to-late 2024 okay that's all I have to say okay for now I hope you enjoyed this review I have closing " \
                "things to say like hit the thumbs up button on your way up if you enjoyed this video check out my store at Paul's Hardware. " \
                "Net for shirts and other cool stuff you can buy subscribe to my channel if you haven't already and stay tuned for lots " \
                "more content coming at you real soon we'll see you all in the next video"
    url_text3 = ''
    print(get_test_conditions_chatgpt(url_text3))