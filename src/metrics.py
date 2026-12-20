import numpy as np
from sklearn.metrics import f1_score,recall_score,confusion_matrix,average_precision_score,accuracy_score,precision_score

def measure(y_true, scores):
    y=np.asarray(y_true).astype(int); p=np.asarray(scores,dtype=float); pred=(p>=0.5).astype(int)
    tn,fp,fn,tp=confusion_matrix(y,pred,labels=[0,1]).ravel()
    return {
      'n_test':int(len(y)), 'accuracy':round(float(accuracy_score(y,pred)),4),
      'macro_f1':round(float(f1_score(y,pred,average='macro',zero_division=0)),4),
      'recall_phishing':round(float(recall_score(y,pred,zero_division=0)),4),
      'precision_phishing':round(float(precision_score(y,pred,zero_division=0)),4),
      'fpr':round(float(fp/(fp+tn)) if (fp+tn) else 0.,4),
      'pr_auc':round(float(average_precision_score(y,p)) if len(set(y))==2 else 0.,4),
      'confusion_matrix':[[int(tn),int(fp)],[int(fn),int(tp)]],
    }
