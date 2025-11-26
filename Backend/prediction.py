from app import make_prediction;

sample_input_yes=[[62, 1, 3, 160, 280, 1, 2, 145, 1, 2.3, 1, 2, 7]]
sample_input_no=[[45, 0, 0, 120, 180, 0, 0, 170, 0, 0.0, 0, 0, 3]]
prediction=make_prediction(sample_input_yes)
print('model predicted: ',prediction)
prediction=make_prediction(sample_input_no)
print('model predicted: ',prediction)