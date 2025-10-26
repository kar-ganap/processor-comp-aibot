from tensorflow.keras.applications import ResNet50, MobileNetV2
from tensorflow.keras import layers, models
from tensorflow.keras.preprocessing.image import ImageDataGenerator
from tensorflow.keras.applications.mobilenet_v2 import preprocess_input as preprocess_input_mobilenet_v2

import os
import shutil
import pandas as pd

def create_model(img_height, img_width):
    #base_model = ResNet50(weights='imagenet', include_top=False, input_shape=(img_height, img_width, 3))
    base_model = MobileNetV2(weights='imagenet', include_top=False, input_shape=(img_height, img_width, 3))

    for layer in base_model.layers:
        if not isinstance(layer, layers.BatchNormalization):
            layer.trainable = False
        else:
            layer.trainable = True

    x = base_model.output
    x = layers.GlobalAveragePooling2D()(x)
    x = layers.Dense(1024, activation='relu')(x)
    predictions = layers.Dense(1, activation='sigmoid')(x)  # Binary classification layer

    model = models.Model(inputs=base_model.input, outputs=predictions)
    return model

def predict_barplots(model_path, input_images_path, barplot_subfolder='barplots/', not_barplot_subfolder='not_barplots/'):

    barplot_full_path = os.path.join(input_images_path,barplot_subfolder)
    not_barplot_full_path = os.path.join(input_images_path,not_barplot_subfolder)
    os.makedirs(barplot_full_path, exist_ok=True)
    os.makedirs(not_barplot_full_path, exist_ok=True)

    img_height, img_width = 224, 224
    model = create_model(img_height, img_width)
    model.load_weights(model_path)

    image_files = [f for f in os.listdir(input_images_path) if os.path.isfile(os.path.join(input_images_path, f)) and os.path.splitext(f)[1] == '.JPEG']
    df = pd.DataFrame({'filename': image_files})

    #test_datagen = ImageDataGenerator(preprocessing_function=preprocess_input_resnet)
    test_datagen = ImageDataGenerator(preprocessing_function=preprocess_input_mobilenet_v2)

    test_generator = test_datagen.flow_from_dataframe(
        dataframe=df,
        directory=input_images_path,  # Directory where images are stored
        x_col='filename',  # Column in DataFrame that contains the filenames
        y_col=None,  # No labels
        class_mode=None,  # Since we're not using labels
        target_size=(img_height, img_width),  # Adjust based on your model's input size
        batch_size=1,  # Adjust based on your needs
        shuffle=False)
    # Loop through the test_generator
    for i in range(len(test_generator)):
        # Get the next batch (since batch_size=1, this processes one image)
        x_batch = next(test_generator)

        # Make a prediction
        prediction = model.predict(x_batch)

        # Assuming binary classification and model outputs a probability
        # Adjust the threshold and logic according to your specific model
        predicted_class = 0 if prediction[0][0] < 0.5 else 1

        # Get the filename for the current image
        # test_generator.filenames is ordered, so it matches the iteration
        filename = test_generator.filenames[i]

        # Full path for source file
        src_file_path = os.path.join(input_images_path, filename)

        # Move the file based on the predicted class
        if predicted_class == 0:
            shutil.move(src_file_path, os.path.join(barplot_full_path, os.path.basename(filename)))
        else:
            shutil.move(src_file_path, os.path.join(not_barplot_full_path, os.path.basename(filename)))

if __name__=="__main__":
    model_path = '/Users/gkartik/Downloads/new_resnet50_checkpoints/checkpoints_model_05.hdf5'
    script_dir = os.path.dirname(os.path.abspath(__file__))
    images_folder = 'test_video_frames2/'
    predict_barplots(model_path,os.path.join(script_dir, images_folder))