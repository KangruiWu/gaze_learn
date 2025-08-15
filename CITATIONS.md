# Citations and References

## Academic Citations

If you use this work in your research, please cite the following papers:

### BibTeX Format

```bibtex
@article{todorov2012mujoco,
  title={MuJoCo: A physics engine for model-predictive control},
  author={Todorov, Emanuel and Erez, Tom and Tassa, Yuval},
  journal={2012 IEEE/RSJ International Conference on Intelligent Robots and Systems},
  pages={5026--5033},
  year={2012},
  organization={IEEE}
}

@article{argall2009survey,
  title={A survey of robot learning from demonstration},
  author={Argall, Brenna D and Chernova, Sonia and Veloso, Manuela and Browning, Brett},
  journal={Robotics and autonomous systems},
  volume={57},
  number={5},
  pages={469--483},
  year={2009},
  publisher={Elsevier}
}

@inproceedings{mandlekar2018roboturk,
  title={Roboturk: A crowdsourcing platform for robotic skill learning through imitation},
  author={Mandlekar, Ajay and Booher, Jonathan and Spero, Max and Tung, Albert and Gupta, Abhishek and Zhu, Yuke and Garg, Animesh and Savarese, Silvio and Fei-Fei, Li},
  booktitle={Conference on robot learning},
  pages={879--893},
  year={2018},
  organization={PMLR}
}

@inproceedings{admoni2016predicting,
  title={Predicting user intent through eye gaze for shared autonomy},
  author={Admoni, Henny and Srinivasa, Siddhartha},
  booktitle={2016 AAAI Fall Symposium Series},
  year={2016}
}

@inproceedings{huang2016anticipatory,
  title={Anticipatory robot control for efficient human-robot collaboration},
  author={Huang, Chien-Ming and Mutlu, Bilge},
  booktitle={2016 11th ACM/IEEE International Conference on Human-Robot Interaction (HRI)},
  pages={83--90},
  year={2016},
  organization={IEEE}
}

@inproceedings{ross2011reduction,
  title={A reduction of imitation learning and structured prediction to no-regret online learning},
  author={Ross, St{\'e}phane and Gordon, Geoffrey and Bagnell, Drew},
  booktitle={Proceedings of the fourteenth international conference on artificial intelligence and statistics},
  pages={627--635},
  year={2011},
  organization={JMLR Workshop and Conference Proceedings}
}

@article{ho2016generative,
  title={Generative adversarial imitation learning},
  author={Ho, Jonathan and Ermon, Stefano},
  journal={Advances in neural information processing systems},
  volume={29},
  year={2016}
}
```

## Software and Library References

### GELLO Teleoperation Framework
```bibtex
@misc{gello2023,
  title={GELLO: A General, Low-cost, and Intuitive Teleoperation Framework for Robot Manipulators},
  author={Wu, Philipp and others},
  year={2023},
  publisher={UC Berkeley RAIL Lab},
  url={https://github.com/rail-berkeley/gello_software}
}
```

### MuJoCo Menagerie
```bibtex
@misc{menagerie2022,
  title={MuJoCo Menagerie: A collection of high-quality models for the MuJoCo physics simulator},
  author={Zakka, Kevin and Smith, Andy and Tassa, Yuval and others},
  year={2022},
  publisher={DeepMind},
  url={https://github.com/deepmind/mujoco_menagerie}
}
```

### LeRobot Framework
```bibtex
@misc{lerobot2024,
  title={LeRobot: State-of-the-art Machine Learning for Real-World Robotics},
  author={Hugging Face Team},
  year={2024},
  publisher={Hugging Face},
  url={https://github.com/huggingface/lerobot}
}
```

### GazeTracking Library
```bibtex
@misc{gazetracking2019,
  title={GazeTracking: A library for real-time gaze tracking using computer vision},
  author={Lamé, Antoine},
  year={2019},
  publisher={GitHub},
  url={https://github.com/antoinelame/GazeTracking}
}
```

## Data and Asset Attribution

### Robot Models
- **xArm7**: Original design by UFACTORY, MJCF conversion by DeepMind MuJoCo team
- **Tangram pieces**: Custom 3D models created for manipulation tasks
- **Table and workspace**: Standard MuJoCo asset library

### Motion Libraries
- **Dynamixel SDK**: ROBOTIS Co., Ltd. for servo motor communication
- **Eigenpy**: Stack-of-Tasks team for linear algebra operations

## Acknowledgments

We thank the following research groups and open-source communities:

- **UC Berkeley RAIL Lab** for the GELLO teleoperation framework
- **DeepMind** for MuJoCo physics simulator and model assets
- **Hugging Face** for the LeRobot learning framework
- **ROBOTIS** for Dynamixel hardware and software support
- **Open-source computer vision community** for gaze tracking tools

## License Compliance

This project respects and complies with all upstream licenses:

- **MIT License**: GELLO software, GazeTracking library
- **Apache 2.0**: MuJoCo, Dynamixel SDK
- **BSD License**: Eigenpy, various scientific computing libraries

For commercial use, please ensure compliance with individual component licenses.